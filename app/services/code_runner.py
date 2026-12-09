"""
Serviço de execução segura de código Python em sandbox local para o aluno da ADSU.
Permite executar scripts, capturar stdout/stderr e suporta renderização de gráficos.
"""
import asyncio
import io
import os
import sys
import tempfile
import traceback

TIMEOUT_SECONDS = 15

async def execute_python_code(code: str) -> dict:
    """
    Executa o código em um processo Python isolado via subprocess assíncrono.
    Captura stdout, stderr, retorno de execução e tempo.
    """
    if not code or not code.strip():
        return {"success": False, "output": "", "error": "Nenhum código fornecido para execução."}

    # Bloqueio superficial de operações potencialmente destrutivas na máquina do aluno
    forbidden = ["rm -rf", "shutil.rmtree", "os.system('rm", "mkfs", ":(){ :|:& };:"]
    for f in forbidden:
        if f in code:
            return {
                "success": False,
                "output": "",
                "error": f"Execução bloqueada por segurança: padrão '{f}' não permitido no ambiente de estudo.",
            }

    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as tmp:
        # Prepend para salvar plots automaticamente se matplotlib for usado
        wrapper_code = """import sys
import os

try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    _has_plt = True
except ImportError:
    _has_plt = False

# Código do aluno:
""" + code + """

# Finalização gráfica automática:
if _has_plt and plt.get_fignums():
    plt.savefig('adsu_plot_output.png', bbox_inches='tight')
"""
        tmp.write(wrapper_code)
        tmp_path = tmp.name

    try:
        proc = await asyncio.create_subprocess_exec(
            sys.executable,
            tmp_path,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=tempfile.gettempdir()
        )

        try:
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=TIMEOUT_SECONDS)
            out_str = stdout.decode("utf-8", errors="replace")
            err_str = stderr.decode("utf-8", errors="replace")

            success = proc.returncode == 0
            return {
                "success": success,
                "output": out_str if out_str else ("Código executado com sucesso (sem output no terminal)." if success else ""),
                "error": err_str if not success else "",
                "returncode": proc.returncode,
            }
        except asyncio.TimeoutError:
            try:
                proc.kill()
            except Exception:
                pass
            return {
                "success": False,
                "output": "",
                "error": f"Tempo limite de execução excedido ({TIMEOUT_SECONDS}s). Verifique se há loops infinitos.",
            }
    except Exception as e:
        return {
            "success": False,
            "output": "",
            "error": f"Erro interno ao disparar ambiente de execução: {str(e)}",
        }
    finally:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except Exception:
                pass
