"""Tira da prévia 3D (versoes/, fora do Git) o que o jogo precisa e guarda no projeto (17/12/2026, V6.73).

Corre-se uma vez (ou de novo quando a prévia mudar): python -I ferramentas/motor3d/extrair_previa.py
- ferramentas/motor3d/bibliotecas.js  three.js r147 + SkeletonUtils + FBXLoader/fflate + Reflector + RoomEnvironment (MIT)
- ferramentas/motor3d/motor_base.js   código principal da prévia leve (previa_3d_fm_v2.html, passo 6)
- ferramentas/motor3d/bonecos.js      bonecos novos (Mixamo): jogadores, guarda-redes, público, árbitros, treinadores, balizas
- base/3d/modelos.json                {"MXB": modelos FBX em base64, "MXA": animações compactas} (modelos do utilizador, Tripo + Mixamo)
- ferramentas/motor3d/pav/pavN.js     pavilhões (bancadas, teto, redes, luz B, especiais de cada clube, câmaras)
Os dados dos clubes da prévia (pav0.js: emblemas, camisolas, patrocinadores) não vêm: o jogo já os tem.
"""
import json, pathlib, re, shutil, sys
RAIZ = pathlib.Path(__file__).resolve().parents[2]
V2 = RAIZ / 'versoes' / 'previa_3d_fm_v2.html'
PAVS = RAIZ / 'versoes' / '3d_trabalho' / 'pav'
OUT = RAIZ / 'ferramentas' / 'motor3d'
# ordem da prévia (monta_pav.py), sem pav0 (dados dos clubes), pav5 (lista de clubes da prévia) e pav18 (ecrã de demonstração)
PAV_ORDEM = ['pav1', 'pav2', 'pav3', 'pav4', 'pav15', 'pav6', 'pav7', 'pav8', 'pav9', 'pav10', 'pav12', 'pav13', 'pav14', 'pav16', 'pav17', 'pav11']

s = V2.read_text(encoding='utf-8')
sc = []
for m in re.finditer(r'<script([^>]*)>', s):
    e = s.index('</script>', m.end())
    sc.append(s[m.end():e])
assert len(sc) == 7, len(sc)
(OUT / 'bibliotecas.js').write_text('\n;\n'.join(x.strip() for x in sc[:5]) + '\n', encoding='utf-8')
(OUT / 'motor_base.js').write_text(sc[5], encoding='utf-8')
mx = sc[6]
i = mx.index('const MXB=') + len('const MXB=')
mxb, n1 = json.JSONDecoder().raw_decode(mx[i:])
r = mx[i + n1:]
j = r.index('const MXA=') + len('const MXA=')
mxa, n2 = json.JSONDecoder().raw_decode(r[j:])
code = r[j + n2:]
assert code.lstrip().startswith(';'), code[:40]
(OUT / 'bonecos.js').write_text(code.lstrip()[1:].lstrip('\n'), encoding='utf-8')
(RAIZ / 'base' / '3d' / 'modelos.json').write_text(json.dumps({'MXB': mxb, 'MXA': mxa}, separators=(',', ':')), encoding='utf-8')
(OUT / 'pav').mkdir(exist_ok=True)
for n in PAV_ORDEM:
    shutil.copyfile(PAVS / (n + '.js'), OUT / 'pav' / (n + '.js'))
(OUT / 'pav' / 'ordem.txt').write_text('\n'.join(PAV_ORDEM) + '\n', encoding='utf-8')
sys.stdout.reconfigure(encoding='utf-8')
print('ok', {f.name: round(f.stat().st_size / 1e6, 2) for f in [OUT / 'bibliotecas.js', OUT / 'motor_base.js', OUT / 'bonecos.js', RAIZ / 'base' / '3d' / 'modelos.json']})
