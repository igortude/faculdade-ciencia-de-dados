"""
Serviço de Banco de Dados Relacional local (SQLite) da ADSU.
Lida com persistência estruturada de progresso de estudo, streak e perfil do aluno.
"""
import os
import sqlite3
from datetime import datetime, date, timedelta
from app.config import settings

DB_DIR = os.path.dirname(settings.CHROMA_PATH)  # Usa o mesmo diretório data/ do ChromaDB
DB_PATH = os.path.join(DB_DIR, "adsu.db")

_db_dir_created = False

def get_db_connection() -> sqlite3.Connection:
    """Retorna uma conexão aberta com o banco SQLite local otimizado."""
    global _db_dir_created
    if not _db_dir_created:
        os.makedirs(DB_DIR, exist_ok=True)
        _db_dir_created = True
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    
    # Habilita o modo Write-Ahead Logging (WAL) para melhor concorrência de leitura/escrita
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    return conn

def init_db() -> None:
    """Cria as tabelas necessárias se elas não existirem e estabelece índices."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Tabela de aulas concluídas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS completed_lessons (
            topic_id TEXT PRIMARY KEY,
            completed_at TEXT NOT NULL,
            score INTEGER DEFAULT 0
        )
    """)
    
    # Tabela de perfil / metadados do aluno
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS student_profile (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    """)
    
    # Tabela de Flashcards para Spaced Repetition (FSRS)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS flashcards (
            card_id INTEGER PRIMARY KEY,
            topic_id TEXT NOT NULL,
            concept TEXT NOT NULL,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            state INTEGER DEFAULT 0,
            step INTEGER DEFAULT 0,
            stability REAL,
            difficulty REAL,
            due TEXT NOT NULL,
            last_review TEXT
        )
    """)
    
    # Tabela de Projetos & Portfólio (Fase 6)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            project_id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic_id TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            objectives TEXT NOT NULL,
            tips TEXT NOT NULL,
            criteria TEXT NOT NULL,
            dataset_name TEXT,
            dataset_url TEXT,
            status TEXT NOT NULL DEFAULT 'pending',
            created_at TEXT NOT NULL,
            completed_at TEXT,
            student_notes TEXT,
            github_url TEXT
        )
    """)

    # Versões das aulas geradas. O aluno pode pedir outra explicação do mesmo
    # tópico quando a primeira não ficou clara; cada tentativa fica aqui para
    # ele comparar e voltar à que entendeu melhor.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS lesson_versions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic_id TEXT NOT NULL,
            topic TEXT NOT NULL,
            course TEXT NOT NULL DEFAULT 'data-science',
            semester INTEGER DEFAULT 1,
            module INTEGER DEFAULT 1,
            variant INTEGER NOT NULL DEFAULT 1,
            model TEXT,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    
    # Inicializa valores padrão de perfil se não existirem
    cursor.execute("INSERT OR IGNORE INTO student_profile (key, value) VALUES ('study_streak', '0')")
    cursor.execute("INSERT OR IGNORE INTO student_profile (key, value) VALUES ('last_study_date', '')")
    cursor.execute("INSERT OR IGNORE INTO student_profile (key, value) VALUES ('weekly_goal_lessons', '3')")
    
    # Criação de índices secundários para maximizar a performance de busca
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_flashcards_due ON flashcards (due)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_projects_status ON projects (status)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_projects_topic_id ON projects (topic_id)")
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_lesson_versions_topic "
        "ON lesson_versions (topic_id, course, variant)"
    )
    
    conn.commit()
    conn.close()

def mark_lesson_completed(topic_id: str, score: int = 100) -> int:
    """
    Marca uma aula do roadmap como concluída no banco SQLite e atualiza o streak de estudos.
    
    Returns:
        O streak atualizado do aluno.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    now = datetime.now().isoformat()
    
    # Salva ou atualiza a conclusão da aula
    cursor.execute("""
        INSERT INTO completed_lessons (topic_id, completed_at, score)
        VALUES (?, ?, ?)
        ON CONFLICT(topic_id) DO UPDATE SET
            completed_at = excluded.completed_at,
            score = MAX(score, excluded.score)
    """, (topic_id, now, score))
    
    conn.commit()
    conn.close()
    
    # Atualiza o streak de estudos
    streak = update_streak()
    return streak

def get_completed_lessons() -> list[dict]:
    """Retorna a lista de todas as aulas concluídas e datas."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT topic_id, completed_at, score FROM completed_lessons ORDER BY completed_at DESC")
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


# ---------------------------------------------------------------------------
# Versões das aulas
# ---------------------------------------------------------------------------

def _versao_para_dict(row: sqlite3.Row, com_conteudo: bool = True) -> dict:
    dados = {
        "id": row["id"],
        "topic_id": row["topic_id"],
        "topic": row["topic"],
        "course": row["course"],
        "semester": row["semester"],
        "module": row["module"],
        "variant": row["variant"],
        "model": row["model"],
        "created_at": row["created_at"],
        "chars": len(row["content"]),
    }
    if com_conteudo:
        dados["content"] = row["content"]
    return dados


def save_lesson_version(
    topic_id: str,
    topic: str,
    course: str,
    semester: int,
    module: int,
    content: str,
    model: str | None = None,
) -> dict:
    """
    Guarda uma versão da aula e devolve o registro salvo.

    Se o texto for idêntico ao da última versão do mesmo tópico/trilha (por
    exemplo, abrir de novo uma aula curada), reaproveita o registro em vez de
    criar uma cópia. As versões mais antigas saem quando o teto é atingido.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM lesson_versions WHERE topic_id = ? AND course = ? "
        "ORDER BY variant DESC, id DESC LIMIT 1",
        (topic_id, course),
    )
    ultima = cursor.fetchone()
    if ultima is not None and ultima["content"] == content:
        conn.close()
        return _versao_para_dict(ultima)

    cursor.execute(
        "SELECT COALESCE(MAX(variant), 0) AS maior FROM lesson_versions "
        "WHERE topic_id = ? AND course = ?",
        (topic_id, course),
    )
    variant = int(cursor.fetchone()["maior"]) + 1
    agora = datetime.now().isoformat()

    cursor.execute(
        """
        INSERT INTO lesson_versions
            (topic_id, topic, course, semester, module, variant, model, content, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (topic_id, topic, course, semester, module, variant, model, content, agora),
    )
    novo_id = cursor.lastrowid

    # Poda: mantém as N versões mais recentes deste tópico/trilha.
    limite = max(1, int(settings.LESSON_VERSIONS_MAX))
    cursor.execute(
        """
        DELETE FROM lesson_versions
        WHERE topic_id = ? AND course = ?
          AND id NOT IN (
              SELECT id FROM lesson_versions
              WHERE topic_id = ? AND course = ?
              ORDER BY variant DESC, id DESC
              LIMIT ?
          )
        """,
        (topic_id, course, topic_id, course, limite),
    )
    conn.commit()

    cursor.execute("SELECT * FROM lesson_versions WHERE id = ?", (novo_id,))
    salva = cursor.fetchone()
    conn.close()
    return _versao_para_dict(salva)


def list_lesson_versions(topic_id: str, course: str) -> list[dict]:
    """Metadados das versões guardadas, da mais antiga para a mais recente."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM lesson_versions WHERE topic_id = ? AND course = ? "
        "ORDER BY variant ASC, id ASC",
        (topic_id, course),
    )
    rows = cursor.fetchall()
    conn.close()
    return [_versao_para_dict(row, com_conteudo=False) for row in rows]


def get_lesson_version(version_id: int) -> dict | None:
    """Versão completa (com o markdown), ou None se não existir."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM lesson_versions WHERE id = ?", (version_id,))
    row = cursor.fetchone()
    conn.close()
    return _versao_para_dict(row) if row else None


def get_latest_lesson_version(topic_id: str, course: str) -> dict | None:
    """Versão mais recente de um tópico (usada para evitar repetição)."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM lesson_versions WHERE topic_id = ? AND course = ? "
        "ORDER BY variant DESC, id DESC LIMIT 1",
        (topic_id, course),
    )
    row = cursor.fetchone()
    conn.close()
    return _versao_para_dict(row) if row else None


def delete_lesson_version(version_id: int) -> bool:
    """Apaga uma versão. Retorna False quando ela não existe."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM lesson_versions WHERE id = ?", (version_id,))
    apagou = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return apagou


def get_student_profile() -> dict:
    """Retorna todos os campos de perfil do aluno em formato de dicionário."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT key, value FROM student_profile")
    rows = cursor.fetchall()
    conn.close()
    
    profile = {row["key"]: row["value"] for row in rows}
    
    # Conversões úteis de tipo
    profile["study_streak"] = int(profile.get("study_streak", 0))
    profile["weekly_goal_lessons"] = int(profile.get("weekly_goal_lessons", 3))
    
    return profile

def update_profile_value(key: str, value: str) -> None:
    """Salva ou atualiza um valor de configuração no perfil do aluno."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO student_profile (key, value)
        VALUES (?, ?)
        ON CONFLICT(key) DO UPDATE SET value = excluded.value
    """, (key, str(value)))
    conn.commit()
    conn.close()

def update_streak() -> int:
    """
    Atualiza o streak de estudos do aluno com base na data de hoje e na data do último estudo.
    Regra:
      - Se o último estudo foi hoje: mantém o streak.
      - Se o último estudo foi ontem: incrementa o streak em +1.
      - Se passou mais de 1 dia desde o último estudo: reseta o streak para 1.
      
    Returns:
        O streak de estudos atualizado.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Recupera estado atual do streak
    cursor.execute("SELECT value FROM student_profile WHERE key = 'study_streak'")
    streak = int(cursor.fetchone()["value"])
    
    cursor.execute("SELECT value FROM student_profile WHERE key = 'last_study_date'")
    last_study_str = cursor.fetchone()["value"]
    
    today = date.today()
    
    if last_study_str:
        last_study_date = datetime.fromisoformat(last_study_str).date()
        days_diff = (today - last_study_date).days
        
        if days_diff == 0:
            # Já estudou hoje, mantém o streak atual
            pass
        elif days_diff == 1:
            # Estudou ontem e hoje, incrementa
            streak += 1
            last_study_str = datetime.now().isoformat()
        else:
            # Passou mais de um dia, reseta para 1
            streak = 1
            last_study_str = datetime.now().isoformat()
    else:
        # Primeiro estudo registrado
        streak = 1
        last_study_str = datetime.now().isoformat()
        
    cursor.execute("UPDATE student_profile SET value = ? WHERE key = 'study_streak'", (str(streak),))
    cursor.execute("UPDATE student_profile SET value = ? WHERE key = 'last_study_date'", (last_study_str,))
    
    conn.commit()
    conn.close()
    
    return streak

def save_flashcard(
    card_id: int,
    topic_id: str,
    concept: str,
    question: str,
    answer: str,
    state: int = 0,
    step: int = 0,
    stability: float = None,
    difficulty: float = None,
    due: str = None,
    last_review: str = None
) -> None:
    """Insere ou atualiza um flashcard no banco SQLite."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if due is None:
        from datetime import datetime, timezone
        due = datetime.now(timezone.utc).isoformat()
        
    # Programação defensiva para evitar violações de constraint NOT NULL
    state = 0 if state is None else state
    step = 0 if step is None else step
        
    cursor.execute("""
        INSERT INTO flashcards (
            card_id, topic_id, concept, question, answer, 
            state, step, stability, difficulty, due, last_review
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(card_id) DO UPDATE SET
            state = excluded.state,
            step = excluded.step,
            stability = excluded.stability,
            difficulty = excluded.difficulty,
            due = excluded.due,
            last_review = excluded.last_review
    """, (
        card_id, topic_id, concept, question, answer,
        state, step, stability, difficulty, due, last_review
    ))
    
    conn.commit()
    conn.close()

def get_pending_flashcards(now_str: str) -> list[dict]:
    """Retorna todos os flashcards cuja data de agendamento (due) seja <= agora."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Seleciona cards pendentes ordenados pelo agendamento (mais antigos primeiro)
    cursor.execute("""
        SELECT card_id, topic_id, concept, question, answer, 
               state, step, stability, difficulty, due, last_review
        FROM flashcards
        WHERE due <= ?
        ORDER BY due ASC
    """, (now_str,))
    
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def update_flashcard_fsrs(
    card_id: int,
    state: int,
    step: int,
    stability: float,
    difficulty: float,
    due: str,
    last_review: str
) -> None:
    """Atualiza o estado FSRS e agendamento de um flashcard após estudo."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Programação defensiva
    state = 0 if state is None else state
    step = 0 if step is None else step
    
    cursor.execute("""
        UPDATE flashcards
        SET state = ?,
            step = ?,
            stability = ?,
            difficulty = ?,
            due = ?,
            last_review = ?
        WHERE card_id = ?
    """, (state, step, stability, difficulty, due, last_review, card_id))
    
    conn.commit()
    conn.close()

def get_total_pending_count(now_str: str) -> int:
    """Retorna a quantidade total de flashcards pendentes de revisão."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM flashcards WHERE due <= ?", (now_str,))
    count = cursor.fetchone()[0]
    conn.close()
    return count


import json

def save_project(
    topic_id: str,
    title: str,
    description: str,
    objectives_list: list[str],
    tips: str,
    criteria: str,
    dataset_name: str = None,
    dataset_url: str = None,
    status: str = 'pending'
) -> int:
    """Salva um novo projeto (ou atualiza) no banco SQLite. Retorna o ID do projeto."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    from datetime import datetime, timezone
    created_at = datetime.now(timezone.utc).isoformat()
    objectives_json = json.dumps(objectives_list)
    
    cursor.execute("""
        INSERT INTO projects (
            topic_id, title, description, objectives, tips, 
            criteria, dataset_name, dataset_url, status, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        topic_id, title, description, objectives_json, tips,
        criteria, dataset_name, dataset_url, status, created_at
    ))
    
    project_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return project_id

def get_active_project(topic_id: str = None) -> dict | None:
    """Busca o projeto ativo/pendente mais recente. Opcionalmente busca por tópico."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if topic_id:
        cursor.execute("""
            SELECT * FROM projects 
            WHERE topic_id = ? AND status = 'pending'
            ORDER BY project_id DESC LIMIT 1
        """, (topic_id,))
    else:
        cursor.execute("""
            SELECT * FROM projects 
            WHERE status = 'pending'
            ORDER BY project_id DESC LIMIT 1
        """)
        
    row = cursor.fetchone()
    conn.close()
    
    if row:
        proj = dict(row)
        try:
            proj["objectives"] = json.loads(proj["objectives"])
        except Exception:
            proj["objectives"] = []
        return proj
    return None

def get_portfolio_projects() -> list[dict]:
    """Retorna todos os projetos concluídos pelo aluno, ordenados por data de conclusão."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM projects 
        WHERE status = 'completed'
        ORDER BY completed_at DESC
    """)
    
    rows = cursor.fetchall()
    conn.close()
    
    results = []
    for row in rows:
        proj = dict(row)
        try:
            proj["objectives"] = json.loads(proj["objectives"])
        except Exception:
            proj["objectives"] = []
        results.append(proj)
        
    return results

def complete_project_db(project_id: int, student_notes: str, github_url: str = None) -> bool:
    """Conclui um projeto ativo, inserindo a data atual e as anotações do estudante."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    from datetime import datetime, timezone
    completed_at = datetime.now(timezone.utc).isoformat()
    
    cursor.execute("""
        UPDATE projects
        SET status = 'completed',
            completed_at = ?,
            student_notes = ?,
            github_url = ?
        WHERE project_id = ? AND status = 'pending'
    """, (completed_at, student_notes, github_url, project_id))
    
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0




def reset_student_progress() -> dict:
    """
    Zera o progresso de estudo: aulas concluídas, flashcards, streak e aula atual.

    Mantém o perfil pessoal (identidade, objetivos) e o portfólio de projetos já
    entregues. O acervo de material também é preservado — é biblioteca, não progresso.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM completed_lessons")
    lessons = cursor.rowcount

    cursor.execute("DELETE FROM flashcards")
    flashcards = cursor.rowcount

    cursor.execute("UPDATE student_profile SET value = '0' WHERE key = 'study_streak'")
    cursor.execute("UPDATE student_profile SET value = '' WHERE key = 'last_study_date'")
    cursor.execute("DELETE FROM student_profile WHERE key = 'current_lesson'")

    conn.commit()
    conn.close()

    return {"lessons": lessons, "flashcards": flashcards}
