"""Verificação rápida do jogo e dos scripts.

  python ferramentas/verificar.py jogo/Hoquei_Manager.html   # sintaxe do JavaScript do jogo
  python ferramentas/verificar.py ferramentas/patches/x.py   # sintaxe de um script Python
  python ferramentas/verificar.py --hook                     # modo hook do Claude Code (lê JSON do stdin)

No modo hook só reage a ficheiros do projeto (.py em ferramentas/ e .html em jogo/);
em caso de erro sai com código 2 para o Claude ver a mensagem e corrigir.
"""
import json, pathlib, py_compile, shutil, subprocess, sys, tempfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent

NODE_CHECK = r"""
const fs=require('fs');
const h=fs.readFileSync(process.argv[2],'utf8');
const s=[...h.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]).join('\n');
if(s.length<1000){console.error('Não encontrei o código do jogo no HTML.');process.exit(1);}
try{new Function(s);console.log('JS ok ('+s.length+' caracteres)');}
catch(e){console.error('Erro de sintaxe no JavaScript do jogo: '+e.message);process.exit(1);}
"""


def check_html(path):
    node = shutil.which("node")
    if not node:
        print("node não encontrado: verificação do HTML ignorada")
        return True
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
        f.write(NODE_CHECK)
    r = subprocess.run([node, f.name, str(path)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    pathlib.Path(f.name).unlink(missing_ok=True)
    out = (r.stdout + r.stderr).strip()
    if r.returncode:
        print(out, file=sys.stderr)
        return False
    print(out)
    return True


def check_py(path):
    try:
        py_compile.compile(str(path), doraise=True)
        print(f"Python ok: {path.name}")
        return True
    except py_compile.PyCompileError as e:
        print(f"Erro de sintaxe em {path.name}: {e.msg}", file=sys.stderr)
        return False


def check(path):
    p = pathlib.Path(path)
    if p.suffix == ".py":
        return check_py(p)
    if p.suffix == ".html":
        return check_html(p)
    return True


def hook():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    fp = (data.get("tool_input") or {}).get("file_path")
    if not fp:
        return 0
    p = pathlib.Path(fp).resolve()
    try:
        rel = p.relative_to(RAIZ)
    except ValueError:
        return 0
    relevante = (rel.parts[0] == "ferramentas" and p.suffix == ".py") or (rel.parts[0] == "jogo" and p.suffix == ".html")
    if not relevante or not p.exists():
        return 0
    return 0 if check(p) else 2


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--hook":
        sys.exit(hook())
    alvos = sys.argv[1:] or [str(RAIZ / "jogo" / "Hoquei_Manager.html")]
    sys.exit(0 if all(check(a) for a in alvos) else 1)
