"""
ADSU — Alternative Data Science University
Entry point do servidor FastAPI.

Uso: python main.py
Ou: uvicorn main:app --reload --port 8000
"""
import os
import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.routers import chat, models, lessons, reviews, projects, acervo, tts
from app.config import settings
from app.services.ollama_service import ModelUnavailable
from app.services.memory_service import init_collections, get_collection_stats
from app.services.database import (
    init_db, 
    get_completed_lessons, 
    get_student_profile,
    get_total_pending_count
)
from datetime import datetime, timezone

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Inicializa ChromaDB e SQLite na inicialização do servidor."""
    print("Inicializando ChromaDB...")
    try:
        init_collections()
        print("ChromaDB pronto.")
    except Exception as e:
        print(f"Erro ao inicializar ChromaDB: {e}")

    print("Inicializando SQLite...")
    try:
        init_db()
        print("SQLite pronto.")
    except Exception as e:
        print(f"Erro ao inicializar SQLite: {e}")
    yield

app = FastAPI(
    title="ADSU — Alternative Data Science University",
    description="Plataforma de aprendizado pessoal de Ciência de Dados guiada por IA",
    version="0.6.0",
    lifespan=lifespan,
)

# CORS seguro
allowed_origins = settings.ALLOWED_ORIGINS if settings.ALLOWED_ORIGINS else ["http://localhost:8000", "http://127.0.0.1:8000"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# O app não tem login e executa código do aluno. Por isso só atende pedidos
# feitos para localhost (bloqueia DNS rebinding) e recusa escrita vinda de
# páginas de outros sites (bloqueia CSRF, inclusive POST "simples" sem preflight).
app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.ALLOWED_HOSTS)

METODOS_DE_ESCRITA = {"POST", "PUT", "PATCH", "DELETE"}


@app.middleware("http")
async def recusar_outras_origens(request, call_next):
    origem = request.headers.get("origin")
    if request.method in METODOS_DE_ESCRITA and origem and origem not in allowed_origins:
        return JSONResponse(status_code=403, content={"detail": "Origem não permitida."})
    return await call_next(request)


@app.middleware("http")
async def revalidar_casca_do_app(request, call_next):
    """
    HTML, JS e CSS mudam a cada atualização do app, mas sem Cache-Control o
    navegador pode reutilizar a versão antiga e a interface "não atualiza".
    `no-cache` obriga revalidar (ETag), sem impedir o cache condicional.
    """
    resposta = await call_next(request)
    caminho = request.url.path
    if caminho == "/" or caminho.startswith("/static/"):
        resposta.headers["Cache-Control"] = "no-cache, must-revalidate"
    return resposta

# Servir arquivos estáticos no root e em /static
static_dir = os.path.join(os.path.dirname(__file__), "app", "static")
if not os.path.exists(static_dir):
    os.makedirs(static_dir)

app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.exception_handler(ModelUnavailable)
async def model_unavailable_handler(request, exc: ModelUnavailable):
    """Ollama fora do ar: devolve 503 com instrução, não 500 genérico."""
    return JSONResponse(status_code=503, content={"detail": str(exc)})

@app.get("/")
async def read_index():
    return FileResponse(os.path.join(static_dir, "index.html"))

# Rotas da API
app.include_router(chat.router)
app.include_router(models.router)
app.include_router(lessons.router)
app.include_router(reviews.router)
app.include_router(projects.router)
app.include_router(acervo.router)
app.include_router(tts.router)


@app.get("/health")
async def health():
    """Health check com status de todos os serviços."""
    try:
        stats = get_collection_stats()
        chroma_ok = True
    except Exception:
        stats = {}
        chroma_ok = False

    try:
        profile = get_student_profile()
        completed = get_completed_lessons()
        now_utc = datetime.now(timezone.utc).isoformat()
        pending_count = get_total_pending_count(now_utc)
        sqlite_ok = True
    except Exception:
        profile = {}
        completed = []
        pending_count = 0
        sqlite_ok = False

    all_ok = chroma_ok and sqlite_ok

    return {
        "status": "ok" if all_ok else "degraded",
        "version": "0.6.0",
        "services": {
            "chromadb": "ok" if chroma_ok else "error",
            "sqlite": "ok" if sqlite_ok else "error",
        },
        "collections": stats,
        "student": {
            "lessons_completed": len(completed),
            "streak": profile.get("study_streak", 0),
            "reviews_pending": pending_count,
        },
    }


if __name__ == "__main__":
    print(f"\n🎓 ADSU iniciando em http://localhost:{settings.PORT}")
    print(f"   Mentor: {settings.MENTOR_MODEL}")
    print(f"   Ollama: {settings.OLLAMA_BASE_URL}\n")
    # Servidor de uso pessoal: escuta só em localhost e sem reload automático.
    # Expor em 0.0.0.0 daria acesso à rede local sem autenticação; reload abre
    # um processo extra de observação de arquivos desnecessário em uso normal.
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=settings.PORT,
        reload=os.getenv("ADSU_RELOAD", "false").lower() in ("true", "1", "yes"),
    )
