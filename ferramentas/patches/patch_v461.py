"""V4.61 · Clubes formadores (lista do utilizador, Portugal e Espanha).
- Portugal: AD Valongo, OC Barcelos, UD Oliveirense, Benfica, FC Porto, Sporting, CD Paço de Arcos, HC Turquel.
- Espanha: FC Barcelona (La Masia), CE Noia, Reus Deportiu, Igualada HC, CP Voltregà, HC Liceo (o CP Vic não está no jogo).
- «Condições das Camadas Jovens» com mínimo garantido (`FORMADORES`: referências AD Valongo e FC Barcelona 95, os
  outros 88; Paço de Arcos e Turquel, clubes pequenos mas grandes escolas, 84) — também nas gravações antigas.
- Os jovens da formação destes clubes saem com mais potencial (+6 nas referências, +4 nos outros).
- Clube › Pavilhão principal › Instalações mostra «Clube formador»."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

JS = r"""
// ===== V4.61 · Clubes formadores =====
// [mínimo das condições das camadas jovens, potencial extra dos jovens, texto]
const FORMADORES={
  'AD Valongo':[95,6,'Referência na formação portuguesa'],'FC Barcelona':[95,6,'La Masia, a maior academia de Espanha'],
  'OC Barcelos':[88,4,'Grande base de recrutamento no Minho'],'UD Oliveirense':[88,4,'Escola de formação de excelência'],
  'Benfica':[88,4,'Formação competitiva e equipa B'],'FC Porto':[88,4,'Escalões jovens fortes e equipa B'],
  'Sporting':[88,4,'Formação campeã e ligada à equipa B'],'CD Paço de Arcos':[84,4,'Polo formador de Lisboa'],
  'HC Turquel':[84,4,'Polo formador do Oeste'],'CE Noia':[88,4,'Plantel feito nas camadas jovens'],
  'Reus Deportiu':[88,4,'Escola histórica da Catalunha'],'Igualada HC':[88,4,'Fábrica de talentos da Catalunha'],
  'CP Voltregà':[88,4,'Formação com raízes em Osona'],'HC Liceo':[88,4,'Referência da formação na Galiza']
};
function formadorOf(team){const c=clubs[owningClub(team)];return c?FORMADORES[c.name]??null:null;}
facilityBase=(prev=>function(id,...a){const v=prev(id,...a),f=formadorOf(id);return f?Math.max(v,f[0]):v;})(facilityBase);
academyPlayer=(prev=>function(s,team,role,names){
  prev(s,team,role,names);
  const p=s.players[s.players.length-1],f=formadorOf(team);
  if(p?.academy&&f)p.potential=Math.min(97,(p.potential??60)+f[1]);
})(academyPlayer);
clubTabsPage=(prev=>function(id,own,extra={}){
  const html=prev(id,own,extra),f=formadorOf(id);
  if(!f||!html.includes('Condições das Camadas Jovens'))return html;
  return html.replace(/<dt>Condições das Camadas Jovens<\/dt><dd>[\s\S]*?<\/dd><\/div>/,m=>m+'<div><dt>Clube formador</dt><dd>'+esc(f[2])+'</dd></div>');
})(clubTabsPage);
// gravações antigas: subir até ao mínimo uma vez
renderView=(prev=>function(){
  try{if(state?.youthFac&&!state.form461){state.form461=true;for(const c of clubs){const f=FORMADORES[c.name];if(f&&state.youthFac[c.id]!=null&&state.youthFac[c.id]<f[0])state.youthFac[c.id]=f[0];}}}catch{}
  prev();
})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
