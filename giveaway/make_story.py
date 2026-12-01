"""Make the Tiger Inn giveaway winner story image (1080x1920).

Usage: python3 make_story.py DAY "winning comment text" OUT.jpg [ASSET_ROOT] [WINNER_NAME]
With WINNER_NAME: shows the comment as posted by that person (like Facebook does).
Without it: leaves the comment out (so a tagged friend isn't mistaken for the winner).
ASSET_ROOT is the folder containing giveaway/ and images/ (default: repo root next to this file).
"""
import sys, os, re, textwrap
from PIL import Image, ImageDraw, ImageFilter, ImageFont

day = int(sys.argv[1])
comment = sys.argv[2]
out = sys.argv[3]
root = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
winner = sys.argv[5].strip() if len(sys.argv) > 5 else ''
A = lambda *p: os.path.join(root, *p)

W, H = 1080, 1920
GOLD = (232, 195, 106)
CREAM = (250, 244, 232)
RED = (164, 28, 36)
INK = (28, 30, 33)
GREY = (101, 103, 107)
BUBBLE = (240, 242, 245)

def font(name, size, bold=False):
    f = ImageFont.truetype(A('giveaway', 'assets', name), size)
    if name.startswith('Cinzel'):
        try:
            f.set_variation_by_name('Bold')
        except Exception:
            pass
    return f

def clean(t):
    # strip emoji / symbols PIL fonts can't draw, collapse whitespace
    t = ''.join(ch for ch in t if ord(ch) < 0x2000 or 0x2018 <= ord(ch) <= 0x201F)
    t = re.sub(r'\s+', ' ', t).strip()
    return t or '(sticker or emoji comment)'

def rounded(im, r):
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, im.size[0], im.size[1]], r, fill=255)
    im = im.convert('RGBA'); im.putalpha(m); return im

def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(' '), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=f) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

prize = Image.open(A('giveaway', f'day{day}.jpg')).convert('RGB')
bg = prize.resize((H, H)).crop(((H - W) // 2, 0, (H - W) // 2 + W, H)).filter(ImageFilter.GaussianBlur(28))
bg = Image.blend(bg, Image.new('RGB', (W, H), (10, 8, 6)), 0.62)
canvas = bg.convert('RGBA')
d = ImageDraw.Draw(canvas)

# prize card
card = rounded(prize.resize((800, 800)), 28)
sh = Image.new('RGBA', (840, 840), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([20, 20, 820, 820], 34, fill=(0, 0, 0, 150))
canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)), (120, 70))
canvas.alpha_composite(card, (140, 80))

# headline
y = 920
f_h = font('Cinzel-Bold.ttf', 92)
txt = "TODAY'S WINNER"
d.text(((W - d.textlength(txt, font=f_h)) / 2, y), txt, font=f_h, fill=GOLD)
y += 112
f_s = font('Montserrat-SemiBold.ttf', 34)
sub = f'Day {day} of our 12 Days of Christmas Giveaway'
d.text(((W - d.textlength(sub, font=f_s)) / 2, y), sub, font=f_s, fill=CREAM)
y += 80

def bubble(y, x, avatar, name, text, maxw):
    f_n = font('Montserrat-Bold.ttf', 34); f_t = font('Montserrat-SemiBold.ttf', 38)
    lines = wrap(d, text, f_t, maxw - 60)[:5]
    if len(wrap(d, text, f_t, maxw - 60)) > 5: lines[-1] = lines[-1].rstrip('.,') + '...'
    bw = max(d.textlength(name, font=f_n), *(d.textlength(l, font=f_t) for l in lines)) + 60
    bh = 30 + 44 + len(lines) * 50 + 24
    ax = x; bx = x + 110
    canvas.alpha_composite(avatar, (ax, y))
    d.rounded_rectangle([bx, y, bx + bw, y + bh], 36, fill=BUBBLE)
    d.text((bx + 30, y + 24), name, font=f_n, fill=INK)
    ty = y + 24 + 50
    for l in lines:
        d.text((bx + 30, ty), l, font=f_t, fill=INK); ty += 50
    return y + bh

# generic avatar for the (hidden) commenter
av = Image.new('RGBA', (90, 90), (0, 0, 0, 0)); ad = ImageDraw.Draw(av)
ad.ellipse([0, 0, 90, 90], fill=(190, 194, 199)); ad.ellipse([30, 16, 60, 46], fill=(245, 246, 247)); ad.ellipse([16, 52, 74, 110], fill=(245, 246, 247))
m = Image.new('L', (90, 90), 0); ImageDraw.Draw(m).ellipse([0, 0, 90, 90], fill=255); av.putalpha(Image.composite(av.getchannel('A'), m, m))

if winner:
    y = bubble(y, 60, av, clean(winner), clean(comment), 860)
    y += 34
else:
    f_c = font('Montserrat-SemiBold.ttf', 36)
    for l in wrap(d, "We've replied to the lucky winner's comment on today's post. Check your notifications!", f_c, 900):
        d.text(((W - d.textlength(l, font=f_c)) / 2, y), l, font=f_c, fill=CREAM); y += 48
    y += 30

# Tiger Inn avatar from logo
logo = Image.open(A('images', 'logo.png')).convert('RGBA')
la = Image.new('RGBA', (90, 90), (20, 16, 12, 255)); lg = logo.copy(); lg.thumbnail((74, 74)); la.alpha_composite(lg, ((90 - lg.width) // 2, (90 - lg.height) // 2))
m = Image.new('L', (90, 90), 0); ImageDraw.Draw(m).ellipse([0, 0, 90, 90], fill=255); la.putalpha(m)
reply = "Congratulations, you're today's lucky winner! Please message us to claim your prize."
y = bubble(y, 160 if winner else 60, la, 'The Tiger Inn Bridport', reply, 760 if winner else 860)

# footer banner
f_b = font('Cinzel-Bold.ttf', 44)
foot = 'NEW PRIZE TOMORROW AT 9AM!' if day < 12 else 'THANK YOU FOR ENTERING!'
fy = max(y + 70, H - 190)
bw = d.textlength(foot, font=f_b) + 90
d.rounded_rectangle([(W - bw) / 2, fy, (W + bw) / 2, fy + 96], 14, fill=RED, outline=GOLD, width=3)
d.text(((W - d.textlength(foot, font=f_b)) / 2, fy + 22), foot, font=f_b, fill=CREAM)

canvas.convert('RGB').save(out, 'JPEG', quality=90)
print('saved', out, 'content bottom', y, 'footer', fy)
