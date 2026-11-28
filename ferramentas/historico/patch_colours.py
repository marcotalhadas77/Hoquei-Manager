import pathlib, sys

P = pathlib.Path(sys.argv[1])
html = P.read_text(encoding="utf-8")

def rep(old, new, count):
    global html
    n = html.count(old)
    if n != count:
        raise SystemExit(f"expected {count} of {old[:50]!r}, found {n}")
    html = html.replace(old, new)

rep("const th=crestTint(live.home).club,ta=crestTint(live.away).club;", "const [th,ta]=teamColours(live.home,live.away);", 2)
rep("const th=crestTint(game.home).club,ta=crestTint(game.away).club;", "const [th,ta]=teamColours(game.home,game.away);", 1)
rep("const th=crestTint(game.home),ta=crestTint(game.away);", "const [homeColour,awayColour]=teamColours(game.home,game.away);", 1)
rep("style=\"--h:'+th.club+';--a:'+ta.club+'\"", "style=\"--h:'+homeColour+';--a:'+awayColour+'\"", 1)

JS = r"""
// ===== V3.21 · Cores das equipas sempre distintas =====
function tintHue(colour){const m=/hsl\((\d+)/.exec(colour??'');return m?Number(m[1]):null;}
function teamColours(home,away){
  const h=crestTint(home).club,a=crestTint(away).club;
  const hh=tintHue(h),ha=tintHue(a);
  const close=h===a||hh!==null&&ha!==null&&Math.min(Math.abs(hh-ha),360-Math.abs(hh-ha))<35;
  return [h,close?'#ffd39b':a];
}
"""
anchor = "\n// ===== V3.1 · Menu lateral"
if html.count(anchor) != 1:
    raise SystemExit("anchor")
html = html.replace(anchor, JS + anchor)
P.write_text(html, encoding="utf-8")
print("ok")
