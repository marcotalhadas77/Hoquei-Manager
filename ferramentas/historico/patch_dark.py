import pathlib, sys

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

CSS = """
/* ===== V3.5 · Painéis escuros sobre o pavilhão ===== */
:root{color-scheme:dark;
  --card:rgb(16 23 33 / .9);--bg:rgb(255 255 255 / .045);--line:#ffffff1c;--line-strong:#ffffff33;
  --muted:#a7b4c5;--ink:#e8edf4;
  --club-glow:color-mix(in srgb,var(--club) 52%,#fff);
  --club-wash:color-mix(in srgb,var(--club) 24%,rgb(16 23 33 / .92));
  --good:#2f9a5d;--bad:#d2443b}
body{color:var(--ink)}
.panel{background:var(--card);border-color:var(--line);box-shadow:0 2px 6px #00000040,0 16px 36px -20px #000000a6}
.hero{background:var(--card)}
a,a:visited{color:var(--club-glow)}
::selection{background:var(--club);color:var(--club-ink)}
button,select,.file,input:not([type=file]):not([type=checkbox]):not([type=radio]):not([type=range]){background:#ffffff0d;border:1px solid var(--line-strong);color:var(--ink)}
select option{background:#151d29;color:var(--ink)}
button:hover:not(:disabled),.file:hover{border-color:var(--club-glow);background:color-mix(in srgb,var(--club) 22%,transparent)}
.primary,[aria-current=true]{background:var(--club);color:var(--club-ink);border-color:var(--club)}
.primary:hover:not(:disabled){background:var(--club);filter:brightness(1.1)}
button:focus-visible,select:focus-visible,input:focus-visible,.file:focus-within{outline:2px solid var(--club-glow)}
th{color:var(--muted)}
tr.mine{color:var(--club-glow)}
.eyebrow,small{color:var(--muted)}
.level-arrow.up{color:#82dcb0}.level-arrow.down{color:#ff9caa}
.medical-cross,.medical-badge{color:#ff8c95}
.formation{background:var(--bg)}
.formation span{background:#ffffff12;border-color:var(--line)}
.office-next,.commentator{background:var(--club-wash);border-color:color-mix(in srgb,var(--club) 45%,var(--line))}
.fan-comments strong{color:var(--club-glow)}
.match-feed .fixture.report-goal{background:var(--club-wash);color:var(--ink);border-color:color-mix(in srgb,var(--club) 45%,var(--line))}
.report-goal .goal-heading{color:var(--club-glow)}
.latest-action{background:rgb(255 255 255 / .05);border-color:var(--line-strong)}
.latest-action.is-goal{background:rgb(255 213 110 / .1);border-color:#ffd56e}
.latest-action.is-goal .goal-heading{color:#ffd56e}
.latest-action.is-save{background:rgb(139 216 239 / .08);border-color:#8bd8ef}
.latest-action.is-save>strong{color:#8bd8ef}
.rink-control{background:rgb(255 255 255 / .05);border-color:var(--line-strong)}
.control-teams span:first-child strong{color:#acd8ff}
.control-teams span:last-child strong{color:#ffd39b}
.sponsor-logo:not([hidden]){background:#f4f6f9;border-color:transparent}
details.panel:not([open]){background:rgb(16 23 33 / .7)}
"""
old = "</style>\n</head>"
if html.count(old) != 1:
    raise SystemExit("style anchor")
html = html.replace(old, CSS + old)
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
