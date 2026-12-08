"""Bilyard hisobchi yangilik roligi: ekran rasmlari + Madina ovozi -> 1080x1920 mp4
python bilyard_make.py <ish papka>   (ish papkada: shots/*.png — bilyard_shots.js, tts/*.mp3 — bilyard_tts.py)
"""
import json, os, subprocess, sys, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
WORK = os.path.abspath(sys.argv[1])
OUTF = sys.argv[2] if len(sys.argv) > 2 else os.path.join(WORK, 'bilyard.mp4')
FR = os.path.join(WORK, 'frames'); os.makedirs(FR, exist_ok=True)
TEXT = {x['id']: x['text'] for x in json.load(open(os.path.join(HERE, '..', 'tts', 'bilyard.json'), encoding='utf-8'))}
ICON = os.path.join(HERE, '..', '..', 'docs', 'bilyard', 'icon-512.png')

def F(sz, bold=True):
    for f in (['C:/Windows/Fonts/segoeuib.ttf', 'C:/Windows/Fonts/arialbd.ttf'] if bold else ['C:/Windows/Fonts/segoeui.ttf', 'C:/Windows/Fonts/arial.ttf']):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()

SCENES = [  # id, sarlavha, rasmlar
    ('01', 'Yangi ilova: Bilyard hisobchi', ['01']),
    ('02', 'Botda «Ilovalar» → Bilyard hisobchi', ['02']),
    ('03', 'Boshlash: mijoz va vaqt', ['03']),
    ('04', 'Soat yuradi, summa koʻrinib turadi', ['04']),
    ('05', 'Bar: choy, suv, ichimlik', ['05']),
    ('06', 'Toʻxtatish va hisob', ['06']),
    ('07', 'Hisobot va sof foyda', ['07', '07b']),
    ('08', 'Telefonga ilova qilib oʻrnating', ['08']),
]

def bg():
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(6 + 8 * t), int(70 - 30 * t), int(48 - 18 * t)))
    return im

def frame(sid, title, shot):
    im = bg(); d = ImageDraw.Draw(im)
    # yuqori: belgi + sarlavha
    ic = Image.open(ICON).convert('RGBA').resize((96, 96), Image.LANCZOS)
    im.paste(ic, (60, 70), ic)
    d.text((176, 76), 'Bilyard hisobchi', font=F(34), fill=(160, 230, 200))
    lines = textwrap.wrap(title, 24)
    y = 118
    for ln in lines[:2]:
        d.text((176, y), ln, font=F(50), fill='white'); y += 60
    # telefon
    sc = Image.open(os.path.join(WORK, 'shots', shot + '.png')).convert('RGB')
    pw = 640; ph = int(sc.height * pw / sc.width)
    sc = sc.resize((pw, ph), Image.LANCZOS)
    x0, y0 = (W - pw) // 2, 270
    sh = Image.new('RGBA', (pw + 80, ph + 80), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([40, 50, pw + 40, ph + 50], 56, fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(22)); im.paste(sh, (x0 - 40, y0 - 40), sh)
    d.rounded_rectangle([x0 - 16, y0 - 16, x0 + pw + 16, y0 + ph + 16], 54, fill=(18, 20, 24))
    m = Image.new('L', (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, pw - 1, ph - 1], 40, fill=255)
    im.paste(sc, (x0, y0), m)
    # pastki subtitr
    sub = TEXT[sid].replace('ʻ', 'ʻ')
    f = F(34, False); wl = textwrap.wrap(sub, 50)
    if len(wl) > 5: f = F(30, False); wl = textwrap.wrap(sub, 56)
    ty = y0 + ph + 40
    box_h = len(wl) * (f.size + 10) + 36
    d.rounded_rectangle([40, ty, W - 40, ty + box_h], 28, fill=(0, 0, 0))
    yy = ty + 18
    for ln in wl:
        tw = d.textlength(ln, font=f); d.text(((W - tw) / 2, yy), ln, font=f, fill='white'); yy += f.size + 10
    p = os.path.join(FR, sid + '_' + shot + '.png'); im.save(p); return p

def dur(mp3):
    out = subprocess.run([FF, '-i', mp3], capture_output=True, text=True).stderr
    h, m, s = out.split('Duration: ')[1].split(',')[0].split(':'); return int(h) * 3600 + int(m) * 60 + float(s)

clips, auds = [], []
for sid, title, shots in SCENES:
    a = os.path.join(WORK, 'tts', sid + '.mp3'); total = dur(a) + 0.5
    for k, shot in enumerate(shots):
        png = frame(sid, title, shot); dd = total / len(shots)
        n = int(dd * 30)
        c = os.path.join(FR, sid + '_' + shot + '.mp4')
        vf = (f"scale=2160:3840,zoompan=z='1+0.035*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps=30,"
              f"fade=t=in:st=0:d=0.25,fade=t=out:st={dd - 0.25:.2f}:d=0.25,format=yuv420p")
        subprocess.run([FF, '-y', '-loglevel', 'error', '-loop', '1', '-i', png, '-vf', vf, '-frames:v', str(n), '-c:v', 'libx264', '-preset', 'medium', '-crf', '22', '-r', '30', c], check=True)
        clips.append(c)
    pa = os.path.join(FR, sid + '_a.wav')
    subprocess.run([FF, '-y', '-loglevel', 'error', '-i', a, '-af', 'apad=pad_dur=0.5', '-t', f'{total:.3f}', '-ar', '44100', '-ac', '2', pa], check=True)
    auds.append(pa)
    print(sid, round(total, 1))

lst = os.path.join(FR, 'v.txt'); open(lst, 'w').write(''.join(f"file '{c.replace(os.sep, '/')}'\n" for c in clips))
alst = os.path.join(FR, 'a.txt'); open(alst, 'w').write(''.join(f"file '{c.replace(os.sep, '/')}'\n" for c in auds))
subprocess.run([FF, '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-f', 'concat', '-safe', '0', '-i', alst,
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', OUTF], check=True)
print('tayyor', OUTF, round(os.path.getsize(OUTF) / 1e6, 1), 'MB')
