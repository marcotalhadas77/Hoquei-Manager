"""V4.62 · Clubes formadores fora da Península Ibérica (lista do utilizador): Itália, Argentina, França, Brasil, Suíça,
Chile e Angola. Juntam-se a `FORMADORES` (patch v461): mínimo das Condições das Camadas Jovens + potencial extra dos jovens
+ linha «Clube formador». Nomes no jogo: Concepción Patín Club = CPC, Banco Hispano = Hispano, Centro Valenciano =
Valenciano, Andes Talleres = A. Talleres, Club Leonardo Murialdo = Murialdo, Hockey Novara = Azzurra Novara,
Português do Recife = Clube Português, Sport Club do Recife = Sport, Internacional de Santos = Internacional de Regatas.
Não estão no jogo: Ciudad de Buenos Aires, Vélez Sarsfield, Universidad Católica, Académica de Luanda, 1.º de Agosto."""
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
// ===== V4.62 · Clubes formadores de Itália, Argentina, França, Brasil, Suíça, Chile e Angola =====
Object.assign(FORMADORES,{
  // Itália: Véneto, Toscânia, Lombardia e Piemonte
  'Hockey Trissino':[90,4,'Escola completa do Véneto, do mini-hóquei à Serie A1'],
  'Hockey Bassano':[86,4,'Referência histórica do norte de Itália'],'HC Valdagno':[86,4,'Referência histórica do norte de Itália'],
  'Follonica Hockey':[84,4,'Polo formador da Toscânia'],'CGC Viareggio':[84,4,'Polo formador da Toscânia'],
  'HC Forte dei Marmi':[84,4,'Polo formador da Toscânia'],'Amatori Lodi':[84,4,'Clube histórico da Lombardia'],
  'Azzurra Novara':[82,3,'Clube histórico do Piemonte'],
  // Argentina: San Juan, Mendoza e Buenos Aires
  'UVT':[88,6,'Uma das maiores escolas de San Juan'],'CPC':[88,6,'Uma das maiores escolas de San Juan'],
  'Olimpia':[88,6,'Uma das maiores escolas de San Juan'],'Hispano':[84,4,'Pilar da formação de San Juan'],
  'Valenciano':[84,4,'Pilar da formação de San Juan'],'Richet Zapata':[84,4,'Pilar da formação de San Juan'],
  'Murialdo':[84,4,'Referência da formação em Mendoza'],'A. Talleres':[84,4,'Referência da formação em Mendoza'],
  'Huracan':[80,3,'Trabalho de base em Buenos Aires'],
  // França
  'SCRA Saint-Omer':[88,4,'A maior massa de jovens atletas de França'],'La Vendéenne':[84,4,'Grande polo formador do oeste de França'],
  'Dinan Quévert HC':[84,4,'Grande polo formador do oeste de França'],'SA Mérignac':[82,3,'Formação de referência na região de Bordéus'],
  'CS Noisy Le Grand':[82,3,'Formação de referência na região de Paris'],
  // Brasil
  'Sertãozinho HC':[80,4,'Principal referência do hóquei brasileiro («Hóquei na Escola»)'],
  'Clube Português':[74,3,'Polo formador de Pernambuco'],'Sport':[74,3,'Polo formador de Pernambuco'],
  'Mogiana HC':[74,3,'Formação histórica em São Paulo'],'Internacional de Regatas':[74,3,'Formação histórica em São Paulo'],
  // Suíça, Chile e Angola
  'RHC Diessbach':[76,3,'Lidera a formação suíça'],'RSC Uttigen':[76,3,'Lidera a formação suíça'],'Montreux HC':[76,3,'Lidera a formação suíça'],
  'Thomas Bata':[74,3,'Base da seleção chilena'],'Estudiantil San Miguel':[74,3,'Base da seleção chilena'],
  'Petro de Luanda':[76,3,'Centro de formação de talentos em África']
});
renderView=(prev=>function(){
  try{if(state?.youthFac&&!state.form462){state.form462=true;for(const c of clubs){const f=FORMADORES[c.name];if(f&&state.youthFac[c.id]!=null&&state.youthFac[c.id]<f[0])state.youthFac[c.id]=f[0];}}}catch{}
  prev();
})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
