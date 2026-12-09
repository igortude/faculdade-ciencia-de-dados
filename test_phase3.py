"""
Unit and Integration tests for ADSU Phase 3 (Mentor & Ensino)
This validates the mentor service logic, model routing, lesson prompt builder, and FastAPI routers.
Usage:
  ./venv/bin/python test_phase3.py
"""
import subprocess
import time
import httpx
import sys

from app.services.lesson_generator import detect_lesson_type, build_lesson_prompt, LessonType
from app.services.mentor_service import detect_code_context, get_mentor_model
from app.config import settings

def test_unit_logic():
    print("🧪 Testing Unit Logic (Model Routing & Context Detection)...")
    
    # 1. Test code context detection
    assert detect_code_context("Como criar uma lista em Python?") == True
    assert detect_code_context("O que é regressão linear?") == False
    assert detect_code_context("def sum(a, b): return a + b") == True
    assert detect_code_context("Estou recebendo NameError: name 'pd' is not defined") == True
    assert detect_code_context("Explique de forma simples sem usar código.") == False
    print("✅ Code context detection verified.")

    # 2. Test model routing
    model, prompt = get_mentor_model("Me ajude a corrigir o erro: Traceback (most recent call last)")
    assert model == settings.CODER_MODEL
    assert "Especialista Técnico" in prompt

    model, prompt = get_mentor_model("O que é ciência de dados?")
    assert model == settings.MENTOR_MODEL
    assert "Mentor IA" in prompt
    print("✅ Model routing verified.")

    # 3. Test lesson type detector
    assert detect_lesson_type("Análise Exploratória com Pandas") == LessonType.CODING
    assert detect_lesson_type("Estatística Descritiva") == LessonType.CONCEPTUAL
    assert detect_lesson_type("Regressão Linear") == LessonType.MIXED
    print("✅ Lesson type detection verified.")

    # 4. Test lesson prompt generator contains the 9 sections
    prompt = build_lesson_prompt("Pandas DataFrames", semester=1, module=3, lesson_type=LessonType.CODING)
    assert "## 🎯 Objetivo da Aula" in prompt
    assert "## 💡 Conceito Intuitivo" in prompt
    assert "## 📚 Explicação Técnica" in prompt
    assert "## 💻 Código Comentado" in prompt
    assert "## 📤 Output Esperado" in prompt
    assert "## 🧪 Exercício Guiado" in prompt
    assert "## 🏆 Exercício Independente" in prompt
    assert "## 🔄 Revisão Rápida" in prompt
    assert "## ➡️ Próximo Passo" in prompt
    print("✅ Lesson 9-section prompt generation verified.")
    print("🎉 All unit tests passed!")


def test_integration_api():
    print("\n🚀 Starting FastAPI server for Phase 3 integration tests...")
    process = subprocess.Popen(
        ["./venv/bin/python", "main.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    # Wait for server to boot
    time.sleep(3.0)
    
    if process.poll() is not None:
        stdout, stderr = process.communicate()
        print(f"❌ Server failed to start.\nSTDOUT:\n{stdout}\nSTDERR:\n{stderr}")
        sys.exit(1)
        
    client = httpx.Client(timeout=120.0)
    
    try:
        # Test 1: GET /api/lesson/topics
        print("🔍 Testing GET /api/lesson/topics...")
        resp = client.get("http://localhost:8000/api/lesson/topics")
        assert resp.status_code == 200
        data = resp.json()
        assert "topics" in data
        assert "1" in data["topics"]  # Semester 1
        assert "total" in data
        assert data["total"] > 10
        
        # Test 2: POST /api/exercise/hint
        print("🔍 Testing POST /api/exercise/hint...")
        ex_statement = "Crie uma lista contendo os números de 1 a 5 em Python."
        payload = {
            "exercise": ex_statement,
            "student_answer": "minha lista = [1, 2]"
        }
        resp = client.post("http://localhost:8000/api/exercise/hint", json=payload)
        if resp.status_code != 200:
            print(f"❌ Hint API failed with status {resp.status_code}: {resp.text}")
        assert resp.status_code == 200, f"Status was {resp.status_code}"
        hint_data = resp.json()
        assert "hint" in hint_data
        assert len(hint_data["hint"]) > 0
        print(f"✅ Hint response: {hint_data['hint']}")

        # Test 3: POST /api/exercise/validate
        print("🔍 Testing POST /api/exercise/validate...")
        payload = {
            "exercise": "Crie uma variável chamada 'nome' e atribua o valor 'ADSU'.",
            "student_answer": "nome = 'ADSU'",
            "expected_concept": "Variável de nome 'nome' contendo a string 'ADSU'"
        }
        resp = client.post("http://localhost:8000/api/exercise/validate", json=payload)
        if resp.status_code != 200:
            print(f"❌ Validate API failed with status {resp.status_code}: {resp.text}")
        assert resp.status_code == 200, f"Status was {resp.status_code}"
        val_data = resp.json()
        assert "correct" in val_data
        assert "feedback" in val_data
        assert "explanation" in val_data
        assert "hint" in val_data
        print(f"✅ Validate result: correct={val_data['correct']}, feedback='{val_data['feedback']}'")
        
        # Test 4: POST /api/lesson/generate (Check connection & SSE format)
        print("🔍 Testing POST /api/lesson/generate (SSE streaming)...")
        payload = {
            "topic": "Variáveis em Python",
            "semester": 1,
            "module": 1
        }
        tokens = []
        with httpx.stream(
            "POST",
            "http://localhost:8000/api/lesson/generate",
            json=payload,
            timeout=120.0
        ) as stream_resp:
            if stream_resp.status_code != 200:
                print(f"❌ Generate API failed with status {stream_resp.status_code}")
            assert stream_resp.status_code == 200
            for line in stream_resp.iter_lines():
                if not line:
                    continue
                if line.startswith("data: "):
                    token = line[6:]
                    tokens.append(token)
                    if token == "[DONE]":
                        break
        
        assert len(tokens) > 0
        assert tokens[-1] == "[DONE]"
        print("✅ SSE Lesson stream verified successfully!")
        
        print("\n🎉 ALL PHASE 3 INTEGRATION & API TESTS PASSED SUCCESSFULLY! 🎉")
        
    except AssertionError as e:
        import traceback
        print("❌ Test verification failed (AssertionError)!")
        traceback.print_exc()
        
        # Dump server logs to help debugging
        print("\n=== FASTAPI SERVER LOGS ===")
        process.terminate()
        stdout, stderr = process.communicate()
        print(f"STDOUT:\n{stdout}\nSTDERR:\n{stderr}")
        print("===========================")
        sys.exit(1)
    except Exception as e:
        import traceback
        print(f"❌ Error during tests: {e}")
        traceback.print_exc()
        
        # Dump server logs to help debugging
        print("\n=== FASTAPI SERVER LOGS ===")
        process.terminate()
        stdout, stderr = process.communicate()
        print(f"STDOUT:\n{stdout}\nSTDERR:\n{stderr}")
        print("===========================")
        sys.exit(1)
    finally:
        if process.poll() is None:
            process.terminate()
            process.wait()
        print("👋 Shutdown completed.")

if __name__ == "__main__":
    test_unit_logic()
    test_integration_api()
