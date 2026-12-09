"""
E2E validation script for ADSU Phase 1.
Spins up the FastAPI server, tests /api/models, /health (ChromaDB), and /api/chat (streaming).
"""
import subprocess
import time
import httpx
import sys

def test_e2e():
    print("🚀 Starting FastAPI server for E2E test...")
    process = subprocess.Popen(
        ["./venv/bin/python", "main.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    # Wait for startup
    time.sleep(3.0)
    
    # Check if server is running
    if process.poll() is not None:
        stdout, stderr = process.communicate()
        print(f"❌ Server failed to start.\nSTDOUT:\n{stdout}\nSTDERR:\n{stderr}")
        sys.exit(1)
        
    client = httpx.Client(timeout=30.0)
    
    try:
        # Test 1: Health Check & ChromaDB status
        print("🔍 Testing T1: /health & ChromaDB status...")
        resp = client.get("http://localhost:8000/health")
        assert resp.status_code == 200, f"Health returned {resp.status_code}"
        health_data = resp.json()
        assert health_data["status"] == "ok", f"Health status degraded: {health_data}"
        assert health_data["services"]["chromadb"] == "ok", f"ChromaDB error: {health_data}"
        print("✅ T1 Health check passed successfully!")
        
        # Test 2: Models listing
        print("🔍 Testing T2: /api/models listing...")
        resp = client.get("http://localhost:8000/api/models")
        assert resp.status_code == 200, f"Models returned {resp.status_code}"
        models_data = resp.json()
        
        from app.config import settings
        esperado = (
            settings.ARENA_MODEL
            if (settings.USE_ARENA_AI and settings.ARENA_API_KEY)
            else settings.MENTOR_MODEL
        )
        assert models_data["default_mentor"] == esperado, f"Wrong default mentor: {models_data['default_mentor']}"
        assert models_data["default_coder"] == settings.CODER_MODEL, f"Wrong default coder: {models_data}"
        
        models_list = [m["name"] for m in models_data["models"]]
        print(f"Installed models: {models_list}")
        assert settings.MENTOR_MODEL in models_list, f"{settings.MENTOR_MODEL} is not installed in Ollama!"
        # Os routers da Arena devem estar disponíveis e marcados como recomendados
        recomendados = [m["name"] for m in models_data["models"] if m.get("recommended")]
        assert "coding-router-preview" in recomendados, f"Router ausente: {recomendados}"
        print("✅ T2 Models check passed successfully!")
        
        # Test 3: Chat SSE Streaming
        print("🔍 Testing T3: /api/chat SSE streaming...")
        payload = {
            "message": "Diga apenas: 'Streaming Funcionando!' e nada mais.",
            "model": settings.MENTOR_MODEL
        }
        
        tokens_received = []
        with httpx.stream(
            "POST", 
            "http://localhost:8000/api/chat", 
            json=payload, 
            timeout=30.0
        ) as stream_resp:
            assert stream_resp.status_code == 200, f"Chat returned {stream_resp.status_code}"
            for line in stream_resp.iter_lines():
                if not line:
                    continue
                print(f"SSE line: {line}")
                if line.startswith("data: "):
                    token = line[6:]
                    tokens_received.append(token)
                    if token == "[DONE]":
                        break
        
        assert len(tokens_received) > 0, "No tokens received!"
        assert tokens_received[-1] == "[DONE]", "Stream did not end with [DONE]!"
        print(f"✅ T3 Chat SSE streaming passed successfully! Response: {''.join(tokens_received[:-1])}")
        
        print("\n🎉 ALL E2E TESTS PASSED SUCCESSFULLY! ADSU FOUNDATION IS ROBUST! 🎉")
        
    except AssertionError as e:
        print(f"❌ Test verification failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error during tests: {e}")
        sys.exit(1)
    finally:
        print("🛑 Shutting down FastAPI server...")
        process.terminate()
        process.wait()
        print("👋 Shutdown completed.")

if __name__ == "__main__":
    test_e2e()
