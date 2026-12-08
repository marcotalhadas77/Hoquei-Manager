"""Constrói uma versão completa do Hoquei Manager.

Passos: base de dados -> patches em cadeia -> número da versão -> verificação de sintaxe
-> jogo/Hoquei_Manager.html (+ cópia em versoes/) -> exe -> Ambiente de Trabalho.

Uso:
  python ferramentas/construir.py                 # próxima versão (ex.: 3.59 -> 3.60)
  python ferramentas/construir.py --versao 3.61   # versão escolhida
  python ferramentas/construir.py --sem-exe       # só o HTML (para testar)
  python ferramentas/construir.py --sem-desktop   # não copia para o Ambiente de Trabalho
"""
import argparse, json, os, pathlib, re, shutil, subprocess, sys, tempfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent
FERR = RAIZ / "ferramentas"
ORIGEM = RAIZ / "origem" / "Hoquei_Manager_2026-27_V3.54.html"
BASE = RAIZ / "base" / "hoquei_2026-27_v9.json"
JOGO = RAIZ / "jogo"
VERSOES = RAIZ / "versoes"
EXE = RAIZ / "exe"
CSC = pathlib.Path(os.environ.get("WINDIR", r"C:\Windows")) / "Microsoft.NET" / "Framework64" / "v4.0.30319" / "csc.exe"
DESKTOP = pathlib.Path.home() / "Desktop"


def passo(msg):
    print(f"\n== {msg}", flush=True)


def correr(args, **kw):
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)
    if r.stdout.strip():
        print(r.stdout.strip())
    if r.returncode != 0:
        print(r.stderr.strip())
        sys.exit(f"ERRO: falhou {' '.join(map(str, args[:3]))}...")
    return r


def proxima_versao():
    atual = (RAIZ / "VERSAO").read_text(encoding="utf-8").strip()
    maior, menor = atual.split(".")
    menor = int(menor) + 1
    if menor >= 100:   # 5.99 → 6.00
        return f"{int(maior) + 1}.00"
    return f"{maior}.{menor:02d}"


def patches():
    def chave(p):
        m = re.search(r"v(\d+)", p.stem)
        return int(m.group(1)) if m else 0
    return sorted((FERR / "patches").glob("patch_v*.py"), key=chave)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--versao")
    ap.add_argument("--base", default=str(BASE))
    ap.add_argument("--sem-exe", action="store_true")
    ap.add_argument("--sem-desktop", action="store_true")
    a = ap.parse_args()
    versao = a.versao or proxima_versao()
    if not re.fullmatch(r"\d+\.\d+", versao):
        sys.exit("Versão inválida: usa o formato 3.60")
    py = sys.executable
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="hoquei_"))

    passo(f"1/6 Base de dados ({pathlib.Path(a.base).name})")
    db = tmp / "db.json"
    correr([py, "-I", str(FERR / "build_db.py"), a.base, str(FERR / "dados" / "gameclubs.json"), str(db)])

    passo("2/6 Patches em cadeia")
    atual = ORIGEM
    for i, p in enumerate(patches()):
        out = tmp / f"passo_{i}.html"
        print(f"- {p.name}")
        correr([py, "-I", str(p), str(atual), str(out), str(db)])
        atual = out

    passo(f"3/6 Versão {versao}")
    html = atual.read_text(encoding="utf-8")
    html, n = re.subn(r"Versão \d+\.\d+", f"Versão {versao}", html)
    print(f"{n} sítio(s) atualizados")

    passo("4/6 Verificação de sintaxe")
    final = tmp / "final.html"
    final.write_text(html, encoding="utf-8")
    correr([py, "-I", str(FERR / "verificar.py"), str(final)])

    JOGO.mkdir(exist_ok=True); VERSOES.mkdir(exist_ok=True)
    destino = JOGO / "Hoquei_Manager.html"
    shutil.copyfile(final, destino)
    shutil.copyfile(final, VERSOES / f"Hoquei_Manager_2026-27_V{versao}.html")
    print(f"HTML: {destino}")

    if not a.sem_exe:
        passo("5/6 Exe")
        cs = EXE / "HoqueiManager.cs"
        txt = cs.read_text(encoding="utf-8-sig")
        txt = re.sub(r'(Assembly(?:File)?Version\(")\d+\.\d+\.\d+\.\d+', rf"\g<1>{versao}.0.0", txt)
        cs.write_text(txt, encoding="utf-8-sig")
        exe = JOGO / "Hoquei Manager.exe"
        correr([str(CSC), "/nologo", "/codepage:65001", "/optimize+", "/target:winexe",
                f"/win32icon:{EXE / 'hoquei.ico'}", f"/resource:{destino},jogo.html",
                "/reference:System.Windows.Forms.dll", f"/out:{exe}", str(cs)])
        print(f"Exe: {exe}")
    else:
        passo("5/6 Exe (ignorado: --sem-exe)")

    if not a.sem_desktop and not a.sem_exe:
        passo("6/6 Ambiente de Trabalho")
        shutil.copyfile(JOGO / "Hoquei Manager.exe", DESKTOP / "Hoquei Manager.exe")
        shutil.copyfile(destino, DESKTOP / f"Hoquei Manager 2026-27 V{versao}.html")
        print(f"Copiado para {DESKTOP}")
    else:
        passo("6/6 Ambiente de Trabalho (ignorado)")

    if not a.sem_exe:
        (RAIZ / "VERSAO").write_text(versao + "\n", encoding="utf-8")
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"\nOK · versão {versao} pronta")


if __name__ == "__main__":
    main()
