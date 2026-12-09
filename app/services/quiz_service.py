"""
Serviço de geração automática de Flashcards de Revisão (Quiz) para o FSRS.
Utiliza o LLM local para extrair conceitos-chave e gerar perguntas e respostas
didáticas baseadas nas aulas concluídas.
"""
import json
import re
from datetime import datetime, timezone
import random
from fsrs import Card

from app.services.ollama_service import generate_full_chat
from app.services.database import save_flashcard
from app.config import settings

# Prompt do sistema para extração limpa de flashcards
QUIZ_GENERATOR_SYSTEM_PROMPT = """Você é o Quiz Generator do ADSU (Alternative Data Science University).
Sua missão é ler o conteúdo de uma aula de Ciência de Dados e gerar exatamente 2 a 3 Flashcards (Pergunta & Resposta) focados nos conceitos mais fundamentais discutidos.

Para cada flashcard, você deve produzir:
1. Concept: O nome conceitual curto do que está sendo revisado (máximo 4 palavras).
2. Question: Uma pergunta conceitual que instigue o raciocínio do aluno (não múltipla escolha, mas pergunta aberta para autoteste).
3. Answer: Uma resposta didática, direta e explicativa contendo a essência do conceito (máximo 3 frases).

Você DEVE responder APENAS com um bloco de código JSON válido, sem qualquer texto adicional de introdução ou conclusão. O JSON deve ser uma lista de objetos exatamente na seguinte estrutura:
[
  {
    "concept": "Título do Conceito",
    "question": "Pergunta?",
    "answer": "Resposta ideal."
  }
]
"""

async def generate_flashcards_for_lesson(topic_id: str, lesson_sections: dict) -> list[dict]:
    """
    Consome o LLM para extrair flashcards da aula e os agenda no SQLite usando py-fsrs.
    """
    if not lesson_sections:
        return []
        
    # Concatena o texto das seções conceituais/explicativas da aula
    lesson_text = ""
    for sec_title, sec_content in lesson_sections.items():
        # Foca nas partes conceituais para gerar flashcards de qualidade
        if any(keyword in sec_title.lower() for keyword in ["objetivo", "conceito", "explicação", "revisão"]):
            lesson_text += f"\n\n## {sec_title}\n{sec_content}"
            
    if not lesson_text:
        # Se não houver seções rotuladas, usa todo o conteúdo disponível
        lesson_text = "\n\n".join([f"## {k}\n{v}" for k, v in lesson_sections.items()])

    user_prompt = f"Gere flashcards conceituais para a seguinte aula:\nTópico: {topic_id}\nConteúdo:\n{lesson_text}"
    
    try:
        response_text = await generate_full_chat(
            message=user_prompt,
            model=settings.MENTOR_MODEL,
            system_prompt=QUIZ_GENERATOR_SYSTEM_PROMPT
        )
        
        # Faz parse resiliente do JSON gerado
        flashcards_data = _parse_resilient_json(response_text)
        
        saved_cards = []
        for item in flashcards_data:
            concept = item.get("concept", "Revisão Geral").strip()
            question = item.get("question", "").strip()
            answer = item.get("answer", "").strip()
            
            if not question or not answer:
                continue
                
            # Inicializa cartão FSRS
            card = Card()
            card_dict = card.to_dict()
            
            # Converte data due para string ISO UTC
            due_str = card.due.isoformat() if hasattr(card.due, 'isoformat') else datetime.now(timezone.utc).isoformat()
            
            # Gera ID único aleatório baseado em milissegundos para evitar colisão
            card_id = int(datetime.now(timezone.utc).timestamp() * 1000) + random.randint(1, 999)
            
            # Grava no banco SQLite
            save_flashcard(
                card_id=card_id,
                topic_id=topic_id,
                concept=concept,
                question=question,
                answer=answer,
                state=card_dict.get("state", 0),
                step=card_dict.get("step", 0),
                stability=card_dict.get("stability", 0.0),
                difficulty=card_dict.get("difficulty", 0.0),
                due=due_str,
                last_review=None
            )
            
            saved_cards.append({
                "card_id": card_id,
                "concept": concept,
                "question": question,
                "answer": answer
            })
            
        return saved_cards
        
    except Exception as e:
        print(f"Erro ao gerar flashcards automaticamente: {e}")
        # Retorna fallback simples em caso de falha de RAG/LLM para manter resiliência
        return _save_fallback_flashcard(topic_id)


def _parse_resilient_json(text: str) -> list[dict]:
    """Extrai blocos de código JSON e faz parsing de forma resiliente."""
    # Tenta encontrar blocos de código json: ```json ... ```
    match = re.search(r"```json\s*([\s\S]*?)\s*```", text)
    if match:
        text_to_parse = match.group(1)
    else:
        # Se não achar o bloco markdown, tenta pegar a lista direta [ ... ]
        list_match = re.search(r"(\[\s*\{[\s\S]*\}\s*\])", text)
        if list_match:
            text_to_parse = list_match.group(1)
        else:
            text_to_parse = text.strip()
            
    try:
        data = json.loads(text_to_parse)
        if isinstance(data, list):
            return data
        elif isinstance(data, dict):
            return [data]
        return []
    except json.JSONDecodeError:
        # Último recurso: expressão regular básica para tentar construir dicionários
        # Para robustez corporativa, se quebrar o JSON, retornamos lista vazia e aciona fallback
        return []


def _save_fallback_flashcard(topic_id: str) -> list[dict]:
    """Gera um flashcard de fallback didático para o caso do LLM falhar ou dar timeout."""
    card = Card()
    card_dict = card.to_dict()
    due_str = datetime.now(timezone.utc).isoformat()
    card_id = int(datetime.now(timezone.utc).timestamp() * 1000)
    
    concept = "Revisão de Conteúdo"
    question = f"Quais são os 3 pontos mais cruciais que você aprendeu no tópico '{topic_id}'?"
    answer = "Recorde os conceitos-chave, blocos de sintaxe do código e onde aplicar este conhecimento na prática de Data Science."
    
    save_flashcard(
        card_id=card_id,
        topic_id=topic_id,
        concept=concept,
        question=question,
        answer=answer,
        state=card_dict.get("state", 0),
        step=card_dict.get("step", 0),
        stability=card_dict.get("stability", 0.0),
        difficulty=card_dict.get("difficulty", 0.0),
        due=due_str,
        last_review=None
    )
    
    return [{
        "card_id": card_id,
        "concept": concept,
        "question": question,
        "answer": answer
    }]
