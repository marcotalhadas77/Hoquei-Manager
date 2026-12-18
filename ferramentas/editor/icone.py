"""Ícone do Editor de equipamentos: camisola dourada (cor do jogo) num quadrado escuro. Grava editor.ico e editor.png."""
from PIL import Image, ImageDraw, ImageFont
import os
AQUI = os.path.dirname(os.path.abspath(__file__))
S = 1024
im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.rounded_rectangle([24, 24, S - 24, S - 24], radius=190, fill=(20, 26, 38, 255), outline=(255, 213, 110, 255), width=26)
G, GE, R = (255, 213, 110, 255), (196, 150, 52, 255), (200, 16, 46, 255)
# camisola: corpo + mangas
cam = [(330, 250), (420, 215), (512, 262), (604, 215), (694, 250), (840, 360), (770, 480), (690, 430),
       (690, 810), (334, 810), (334, 430), (254, 480), (184, 360)]
d.polygon(cam, fill=G)
# gola redonda
d.pieslice([420, 160, 604, 330], 0, 180, fill=(20, 26, 38, 255))
d.arc([420, 160, 604, 330], 0, 180, fill=GE, width=22)
# punhos e faixa
d.line([(770, 480), (840, 360)], fill=R, width=34)
d.line([(254, 480), (184, 360)], fill=R, width=34)
d.rectangle([334, 520, 690, 580], fill=R)
# número
try:
    F = ImageFont.truetype('ariblk.ttf', 230)
except OSError:
    F = ImageFont.load_default()
d.text((512, 695), '7', fill=(20, 26, 38, 255), anchor='mm', font=F)
im.save(os.path.join(AQUI, 'editor.png'))
im.save(os.path.join(AQUI, 'editor.ico'), sizes=[(256, 256), (48, 48), (32, 32), (16, 16)])
print('ok')
