"""V4.25 · Visão do clube em abas (como em Clube): Situação · Direção · Adeptos · Imprensa · Clube em números
(o histórico da carreira continua fora da Visão do clube, como pedido antes).
No fecho da época a revisão aparece na aba Situação."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("  return '<div class=\"fx-page vs-page\">'+hero+review+job+board+fans+next+press+meet+nums+hist+'</div>';\n};",
r"""  const VS_TABS=[['situacao','Situação'],['direcao','Direção'],['adeptos','Adeptos'],['imprensa','Imprensa'],['numeros','Clube em números']];
  if(!VS_TABS.some(([k])=>k===vsTab))vsTab='situacao';
  const sw='<div class="fx-switch vs-switch">'+VS_TABS.map(([k,v])=>'<button data-vs-tab="'+k+'"'+(vsTab===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div>';
  const heroTabs=hero.replace('</p></div></div></section>','</p>'+sw+'</div></div></section>');
  const body={situacao:review+job,direcao:board+meet,adeptos:fans+next,imprensa:press,numeros:nums}[vsTab];
  return '<div class="fx-page vs-page">'+heroTabs+body+'</div>';
};""", "vs-return")

JS = r"""
// ===== V4.25 · Abas da Visão do clube =====
let vsTab='situacao';
document.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-vs-tab]');if(!t||!state)return;
  e.preventDefault();e.stopImmediatePropagation();vsTab=t.dataset.vsTab;render();
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
