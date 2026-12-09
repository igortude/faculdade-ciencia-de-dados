"""
Acervo pessoal do aluno — a biblioteca que o modelo local consulta (RAG).

Mesmo princípio do iTude/ITA, adaptado ao ChromaDB que a ADSU já usa:

    fonte (PDF / URL / texto colado)
        -> extração de texto
        -> limpeza
        -> chunks com sobreposição
        -> ChromaDB (coleção "acervo")
        -> busca semântica injetada no prompt do mentor e na geração de aulas

Importante: isto NÃO treina nem altera o modelo. "Ensinar" aqui significa
indexar material. O modelo continua o mesmo, mas passa a responder com base
no que o aluno adicionou — e citando a fonte.

Dependências externas (opcionais, detectadas em runtime):
    pdftotext  (poppler-utils)  -> PDF
    pandoc                      -> DOCX / ODT / RTF
    pypdf                       -> fallback para PDF
"""
from __future__ import annotations

import hashlib
import html as html_lib
import ipaddress
import re
import socket
import subprocess
import tempfile
import unicodedata
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse

import httpx

from app.services.memory_service import get_chroma_client

# ---------------------------------------------------------------------------
# Limites (protegem a máquina e o prompt do modelo)
# ---------------------------------------------------------------------------
CHUNK_SIZE = 1200
CHUNK_OVERLAP = 150
MAX_SOURCE_CHARS = 600_000       # ~500 chunks por fonte
MAX_CHUNKS = 500
MAX_UPLOAD_BYTES = 20 * 1024 * 1024
MAX_URL_BYTES = 5 * 1024 * 1024
URL_TIMEOUT = 20.0
MAX_REDIRECTS = 4

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36 ADSU-Acervo/1.0"
)

COLLECTION = "acervo"


def _collection():
    return get_chroma_client().get_or_create_collection(
        name=COLLECTION,
        metadata={"description": "Material do aluno: PDFs, páginas e notas (RAG)"},
    )


# ---------------------------------------------------------------------------
# Extração de texto
# ---------------------------------------------------------------------------
class _HTMLText(HTMLParser):
    """Extrator de texto baseado só na stdlib — sem BeautifulSoup."""

    SKIP = {"script", "style", "noscript", "svg", "iframe", "canvas", "template"}
    BLOCK = {
        "p", "div", "br", "li", "tr", "td", "th", "h1", "h2", "h3", "h4",
        "h5", "h6", "section", "article", "blockquote", "pre", "table",
        "ul", "ol", "dt", "dd", "hr", "main", "figure", "figcaption",
    }
    NOISE = {"nav", "footer", "aside", "form", "button"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.title = ""
        self._in_title = False
        self._skip_depth = 0
        self._noise_depth = 0

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag in self.SKIP:
            self._skip_depth += 1
        elif tag in self.NOISE:
            self._noise_depth += 1
        elif tag == "title":
            self._in_title = True
        elif tag in self.BLOCK:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in self.SKIP and self._skip_depth:
            self._skip_depth -= 1
        elif tag in self.NOISE and self._noise_depth:
            self._noise_depth -= 1
        elif tag == "title":
            self._in_title = False
        elif tag in self.BLOCK:
            self.parts.append("\n")

    def handle_data(self, data):
        if self._skip_depth or self._noise_depth:
            return
        if self._in_title:
            self.title += data
            return
        if data.strip():
            self.parts.append(data)

    def text(self) -> str:
        return _clean_text("".join(self.parts))


def _clean_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\u00a0", " ")
    text = re.sub(r"[ \t\f\v]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def html_to_text(html: str) -> tuple[str, str]:
    """Converte HTML em (título, texto limpo)."""
    parser = _HTMLText()
    try:
        parser.feed(html)
        parser.close()
    except Exception:
        # HTML malformado: cai para uma limpeza por regex
        raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
        raw = re.sub(r"(?s)<[^>]+>", " ", raw)
        return "", _clean_text(html_lib.unescape(raw))
    return _clean_text(parser.title)[:200], parser.text()


def _run(cmd: list[str], timeout: int = 90) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, timeout=timeout, check=False)


def pdf_to_text(data: bytes) -> str:
    """Extrai texto de um PDF. pdftotext primeiro; pypdf como fallback."""
    with tempfile.NamedTemporaryFile(suffix=".pdf") as tmp:
        tmp.write(data)
        tmp.flush()

        if _which("pdftotext"):
            proc = _run(["pdftotext", "-layout", "-enc", "UTF-8", tmp.name, "-"])
            if proc.returncode == 0:
                text = _clean_text(proc.stdout.decode("utf-8", errors="replace"))
                if len(text) >= 40:
                    return text

    # Fallback: pypdf (instalado como dependência)
    try:
        from pypdf import PdfReader

        with tempfile.NamedTemporaryFile(suffix=".pdf") as tmp:
            tmp.write(data)
            tmp.flush()
            reader = PdfReader(tmp.name)
            text = _clean_text("\n\n".join(page.extract_text() or "" for page in reader.pages))
            if len(text) >= 40:
                return text
    except Exception:
        pass

    raise ValueError(
        "Não consegui extrair texto deste PDF. Se for digitalizado (imagem), "
        "precisa de OCR antes de adicionar ao acervo."
    )


def _which(binary: str) -> bool:
    from shutil import which

    return which(binary) is not None


def _decode(data: bytes) -> str:
    for enc in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def _pandoc_to_text(data: bytes, suffix: str) -> str:
    if not _which("pandoc"):
        raise ValueError("Este formato precisa do pandoc instalado (docx/odt/rtf).")
    with tempfile.NamedTemporaryFile(suffix=suffix) as tmp:
        tmp.write(data)
        tmp.flush()
        proc = _run(["pandoc", "-t", "plain", tmp.name])
    if proc.returncode != 0:
        raise ValueError("Falha ao converter o documento com pandoc.")
    return _clean_text(proc.stdout.decode("utf-8", errors="replace"))


def extract_document(filename: str, data: bytes) -> tuple[str, str, str]:
    """
    Extrai texto de um arquivo enviado.

    Returns:
        (título, texto, origem)
    """
    if not data:
        raise ValueError("Arquivo vazio.")

    name = Path(filename or "material").name
    suffix = Path(name).suffix.lower()
    title = Path(name).stem.replace("_", " ").replace("-", " ").strip() or "Material"

    if suffix == ".pdf":
        text = pdf_to_text(data)
    elif suffix in (".docx", ".odt", ".rtf"):
        text = _pandoc_to_text(data, suffix)
    elif suffix in (".txt", ".md", ".markdown", ".csv", ".tsv", ".json", ".py", ".html", ".htm"):
        raw = _decode(data)
        if suffix in (".html", ".htm"):
            html_title, text = html_to_text(raw)
            title = html_title or title
        else:
            text = _clean_text(raw)
    else:
        raise ValueError(
            f"Formato não suportado: {suffix or 'sem extensão'}. "
            "Use PDF, TXT, MD, CSV, DOCX, ODT ou RTF."
        )

    if len(text) < 40:
        raise ValueError("O texto extraído é curto demais para ser útil.")
    return title, text, name


# ---------------------------------------------------------------------------
# Coleta de URL
# ---------------------------------------------------------------------------
def _assert_public_url(url: str) -> str:
    """Recusa esquemas estranhos e endereços internos (SSRF)."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("A URL precisa começar com http:// ou https://")
    host = (parsed.hostname or "").strip().lower()
    if not host:
        raise ValueError("URL sem domínio.")
    if host in ("localhost",) or host.endswith(".local") or host.endswith(".internal"):
        raise ValueError("Endereço interno bloqueado.")
    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror as exc:
        raise ValueError(f"Não consegui resolver o domínio {host}.") from exc
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_reserved
            or ip.is_multicast
            or ip.is_unspecified
        ):
            raise ValueError("Endereço interno bloqueado.")
    return url


async def _fetch(url: str) -> tuple[bytes, str]:
    """Baixa uma URL pública com limite de tamanho e validação de cada salto."""
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,text/plain,application/pdf;q=0.9,*/*;q=0.5",
        "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.7",
    }
    async with httpx.AsyncClient(
        timeout=httpx.Timeout(URL_TIMEOUT),
        follow_redirects=False,
        headers=headers,
    ) as client:
        for _ in range(MAX_REDIRECTS + 1):
            url = _assert_public_url(url)
            async with client.stream("GET", url) as resp:
                if resp.status_code in (301, 302, 303, 307, 308):
                    location = resp.headers.get("location")
                    if not location:
                        raise ValueError("Redirecionamento sem destino.")
                    url = urljoin(url, location)
                    continue
                if resp.status_code >= 400:
                    raise ValueError(f"O site respondeu HTTP {resp.status_code}.")
                content_type = (resp.headers.get("content-type") or "").split(";")[0].strip().lower()
                chunks = bytearray()
                async for part in resp.aiter_bytes():
                    chunks.extend(part)
                    if len(chunks) > MAX_URL_BYTES:
                        raise ValueError("Página grande demais (limite de 5 MB).")
                return bytes(chunks), content_type
    raise ValueError("Redirecionamentos demais.")


async def extract_url(url: str) -> tuple[str, str, str]:
    """Baixa e extrai (título, texto, origem) de uma URL pública."""
    data, content_type = await _fetch(url)
    if content_type == "application/pdf" or urlparse(url).path.lower().endswith(".pdf"):
        return _pdf_title(url), pdf_to_text(data), url
    raw = _decode(data)
    title, text = html_to_text(raw)
    if not title:
        title = urlparse(url).path.rsplit("/", 1)[-1] or urlparse(url).hostname or "Página"
    if len(text) < 40:
        raise ValueError("A página não tem texto suficiente (pode ser só JavaScript).")
    return title[:200], text, url


def _pdf_title(url: str) -> str:
    name = urlparse(url).path.rsplit("/", 1)[-1] or "Documento"
    return name.rsplit(".", 1)[0].replace("_", " ").replace("-", " ") or "Documento"


# ---------------------------------------------------------------------------
# Chunking
# ---------------------------------------------------------------------------
def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Divide o texto em blocos com sobreposição, preservando parágrafos."""
    text = _clean_text(text)
    if not text:
        return []

    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    buffer = ""

    def flush() -> None:
        nonlocal buffer
        if buffer.strip():
            chunks.append(buffer.strip())
        buffer = ""

    for paragraph in paragraphs:
        # Parágrafo sozinho maior que o chunk: corta em janelas
        while len(paragraph) > size:
            flush()
            chunks.append(paragraph[:size].strip())
            paragraph = paragraph[size - overlap:] if overlap else paragraph[size:]

        candidate = f"{buffer}\n\n{paragraph}" if buffer else paragraph
        if len(candidate) <= size:
            buffer = candidate
        else:
            tail = buffer[-overlap:] if overlap and buffer else ""
            flush()
            buffer = f"{tail}\n\n{paragraph}".strip() if tail else paragraph

    flush()

    # Remove duplicatas vazias mantendo a ordem
    seen: set[str] = set()
    unique: list[str] = []
    for chunk in chunks:
        key = chunk[:120]
        if chunk and key not in seen:
            seen.add(key)
            unique.append(chunk)
    return unique[:MAX_CHUNKS]


# ---------------------------------------------------------------------------
# Indexação / consulta
# ---------------------------------------------------------------------------
def _source_id(origin: str) -> str:
    normalized = unicodedata.normalize("NFC", origin.strip().lower())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]


def ingest_text(title: str, text: str, origin: str, kind: str = "nota") -> dict:
    """
    Indexa um material no acervo. Reindexar a mesma origem substitui a versão
    anterior (idempotente).

    Returns:
        Resumo: source_id, title, kind, origin, chunks, chars
    """
    text = _clean_text(text)[:MAX_SOURCE_CHARS]
    chunks = chunk_text(text)
    if not chunks:
        raise ValueError("Não há texto suficiente para indexar.")

    source_id = _source_id(origin)
    collection = _collection()

    # Reingestão limpa os chunks antigos da mesma origem
    try:
        collection.delete(where={"source_id": source_id})
    except Exception:
        pass

    now = datetime.now(timezone.utc).isoformat()
    ids = [f"acervo-{source_id}-{i:03d}" for i in range(len(chunks))]
    metadatas = [
        {
            "source_id": source_id,
            "title": (title or "Material")[:200],
            "origin": origin[:500],
            "kind": kind,
            "chunk_index": i,
            "chunk_chars": len(chunk),
            "ingested_at": now,
        }
        for i, chunk in enumerate(chunks)
    ]

    for start in range(0, len(chunks), 64):
        end = start + 64
        collection.upsert(
            ids=ids[start:end],
            documents=chunks[start:end],
            metadatas=metadatas[start:end],
        )

    return {
        "source_id": source_id,
        "title": title or "Material",
        "kind": kind,
        "origin": origin,
        "chunks": len(chunks),
        "chars": len(text),
    }


def ingest_document(filename: str, data: bytes) -> dict:
    """Extrai e indexa um arquivo enviado."""
    if len(data) > MAX_UPLOAD_BYTES:
        raise ValueError("Arquivo maior que 20 MB.")
    title, text, origin = extract_document(filename, data)
    return ingest_text(title=title, text=text, origin=f"arquivo:{origin}", kind="arquivo")


async def ingest_url(url: str, title: str | None = None) -> dict:
    """Baixa, extrai e indexa uma página ou PDF público."""
    extracted_title, text, origin = await extract_url(url)
    return ingest_text(
        title=(title or extracted_title)[:200],
        text=text,
        origin=origin,
        kind="url",
    )


def search_acervo(
    query_text: str,
    n_results: int = 3,
    max_distance: float = 1.35,
) -> list[dict]:
    """
    Busca semântica no acervo.

    O limite de distância evita injetar material irrelevante no prompt.
    """
    query_text = (query_text or "").strip()
    if not query_text:
        return []

    collection = _collection()
    if collection.count() == 0:
        return []

    result = collection.query(
        query_texts=[query_text],
        n_results=max(1, min(n_results, 6)),
    )

    output: list[dict] = []
    ids = result.get("ids") or [[]]
    if not ids or not ids[0]:
        return []

    for i, doc_id in enumerate(ids[0]):
        distance = result["distances"][0][i] if result.get("distances") else None
        if distance is not None and distance > max_distance:
            continue
        output.append(
            {
                "id": doc_id,
                "text": result["documents"][0][i],
                "metadata": result["metadatas"][0][i],
                "distance": distance,
            }
        )
    return output


def list_sources() -> list[dict]:
    """Lista as fontes do acervo, agrupadas por origem."""
    collection = _collection()
    if collection.count() == 0:
        return []

    data = collection.get(include=["metadatas"])
    grouped: dict[str, dict] = {}

    for metadata in data.get("metadatas") or []:
        if not metadata:
            continue
        source_id = metadata.get("source_id")
        if not source_id:
            continue
        item = grouped.setdefault(
            source_id,
            {
                "source_id": source_id,
                "title": metadata.get("title", "Material"),
                "origin": metadata.get("origin", ""),
                "kind": metadata.get("kind", "nota"),
                "chunks": 0,
                "chars": 0,
                "ingested_at": metadata.get("ingested_at", ""),
            },
        )
        item["chunks"] += 1
        item["chars"] += int(metadata.get("chunk_chars") or 0)
        if metadata.get("ingested_at", "") > item["ingested_at"]:
            item["ingested_at"] = metadata["ingested_at"]

    return sorted(grouped.values(), key=lambda item: item.get("ingested_at", ""), reverse=True)


def delete_source(source_id: str) -> bool:
    """Remove uma fonte inteira do acervo."""
    if not source_id or not re.fullmatch(r"[a-f0-9]{16}", source_id):
        raise ValueError("Identificador de fonte inválido.")
    collection = _collection()
    before = collection.count()
    collection.delete(where={"source_id": source_id})
    return collection.count() < before


def acervo_stats() -> dict:
    """Contagem de fontes e trechos indexados."""
    collection = _collection()
    sources = list_sources()
    return {"sources": len(sources), "chunks": collection.count()}
