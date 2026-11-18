"""Istanbul Sende - ikon ve açılış ekranı üretici (Pillow + numpy).
Çalıştırma:  python3 resources/make_icons.py
Çıktı:       resources/android/res/...  ve  resources/logo-512.png
"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "android", "res")
W = 2048            # çizim tuval boyutu (1024'e küçültülür)
K = W / 1024.0      # koordinat ölçeği (tasarım 1024 üzerinden)

def hexrgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def vgrad(size, top, bottom):
    t = np.linspace(0, 1, size)[:, None, None]
    a = np.array(hexrgb(top))[None, None, :]; b = np.array(hexrgb(bottom))[None, None, :]
    arr = (a * (1 - t) + b * t) * np.ones((size, size, 1))
    return Image.fromarray(arr.astype("uint8"), "RGB").convert("RGBA")

def background():
    """Lacivert → koyu gece mavisi, üstte hafif ışık hâlesi + yıldızlar."""
    img = vgrad(W, "#16245a", "#050a1c")
    yy, xx = np.mgrid[0:W, 0:W]
    d = np.sqrt((xx - W * 0.5) ** 2 + (yy - W * 0.38) ** 2) / (W * 0.55)
    glow = np.clip(1 - d, 0, 1) ** 2 * 70
    arr = np.array(img).astype("float32")
    arr[..., 0] += glow * 0.35; arr[..., 1] += glow * 0.7; arr[..., 2] += glow * 1.0
    img = Image.fromarray(np.clip(arr, 0, 255).astype("uint8"), "RGBA")
    d = ImageDraw.Draw(img)
    for x, y, r, a in [(150,170,5,200),(860,130,4,170),(930,420,4,150),(110,520,3,140),
                       (240,860,4,120),(900,880,5,130),(70,300,3,120),(780,90,3,140)]:
        d.ellipse([(x-r)*K, (y-r)*K, (x+r)*K, (y+r)*K], fill=(200, 225, 255, a))
    return img

def foreground():
    """Şeffaf katman: konum iğnesi + içinde İstanbul silueti (güvenli alan içinde)."""
    S = lambda v: v * K
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))

    cx, cy, R, tip = 512, 428, 222, 812
    phi = math.acos(R / (tip - cy))
    tx = R * math.sin(phi); ty = cy + R * math.cos(phi)

    # iğne gölgesi
    sh = Image.new("RGBA", (W, W), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    off = 16
    sd.ellipse([S(cx-R), S(cy-R+off), S(cx+R), S(cy+R+off)], fill=(0, 0, 0, 120))
    sd.polygon([(S(cx-tx), S(ty+off)), (S(cx+tx), S(ty+off)), (S(cx), S(tip+off))], fill=(0, 0, 0, 120))
    layer = Image.alpha_composite(layer, sh.filter(ImageFilter.GaussianBlur(S(14))))

    # iğne gövdesi (cyan → mavi degrade)
    pin_mask = Image.new("L", (W, W), 0); pd = ImageDraw.Draw(pin_mask)
    pd.ellipse([S(cx-R), S(cy-R), S(cx+R), S(cy+R)], fill=255)
    pd.polygon([(S(cx-tx), S(ty)), (S(cx+tx), S(ty)), (S(cx), S(tip))], fill=255)
    pin = vgrad(W, "#5ccbff", "#2563eb"); pin.putalpha(pin_mask)
    layer = Image.alpha_composite(layer, pin)

    # iç disk (beyaz-açık mavi gökyüzü)
    r2 = 176
    disc_mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(disc_mask).ellipse([S(cx-r2), S(cy-r2), S(cx+r2), S(cy+r2)], fill=255)
    inner = vgrad(W, "#ffffff", "#cfe9ff")
    art = ImageDraw.Draw(inner)

    navy = "#0a1537"
    ground = 520
    # hilal (turuncu)
    hx, hy, hr = 598, 352, 36
    art.ellipse([S(hx-hr), S(hy-hr), S(hx+hr), S(hy+hr)], fill="#f97316")
    art.ellipse([S(hx-hr+16), S(hy-hr-8), S(hx+hr+16), S(hy+hr-8)], fill="#e5f3ff")
    # yıldız (küçük)
    sx, sy, sr = 650, 340, 11
    pts = []
    for i in range(10):
        ang = -math.pi/2 + i*math.pi/5; rr = sr if i % 2 == 0 else sr*0.42
        pts.append((S(sx + rr*math.cos(ang)), S(sy + rr*math.sin(ang))))
    art.polygon(pts, fill="#f97316")

    def dome(x, base, r, flat=1.0):
        art.pieslice([S(x-r), S(base-r*flat), S(x+r), S(base+r*flat)], 180, 360, fill=navy)
    # Ayasofya: ana kubbe + yarım kubbeler + alt gövde
    art.rectangle([S(405), S(ground-6), S(619), S(ground+80)], fill=navy)
    dome(512, ground, 72)
    dome(440, ground, 38); dome(584, ground, 38)
    dome(400, ground, 22); dome(624, ground, 22)
    art.rectangle([S(508), S(ground-92), S(516), S(ground-70)], fill=navy)  # kubbe tepe ucu
    art.ellipse([S(503), S(ground-102), S(521), S(ground-84)], fill=navy)
    # minareler
    for mx in (356, 668):
        art.rectangle([S(mx-9), S(ground-150), S(mx+9), S(ground+4)], fill=navy)
        art.rectangle([S(mx-14), S(ground-112), S(mx+14), S(ground-104)], fill=navy)  # şerefe
        art.polygon([(S(mx-10), S(ground-150)), (S(mx+10), S(ground-150)), (S(mx), S(ground-196))], fill=navy)
    # deniz
    art.rectangle([S(cx-r2-4), S(ground+4), S(cx+r2+4), S(cy+r2+4)], fill="#0d2b63")
    for i, (yy_, a) in enumerate([(558, 255), (586, 190)]):
        pts = []
        for x in range(int(cx-r2-4), int(cx+r2+5), 6):
            pts.append((S(x), S(yy_ + 5*math.sin((x + i*20) / 16.0))))
        art.line(pts, fill=(56, 189, 248, a), width=int(S(6)), joint="curve")

    inner.putalpha(disc_mask)
    layer = Image.alpha_composite(layer, inner)

    # iç halka vurgusu
    ring = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse([S(cx-r2), S(cy-r2), S(cx+r2), S(cy+r2)],
                                 outline=(255, 255, 255, 230), width=int(S(7)))
    return Image.alpha_composite(layer, ring)

def save(img, path, size):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.resize((size, size), Image.LANCZOS).save(path, optimize=True)

def rounded(img, radius_frac=0.22):
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, img.size[0]-1, img.size[1]-1],
                                        radius=int(img.size[0]*radius_frac), fill=255)
    out = img.copy(); out.putalpha(m); return out

def circle(img):
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).ellipse([0, 0, img.size[0]-1, img.size[1]-1], fill=255)
    out = img.copy(); out.putalpha(m); return out

def main():
    bg, fg = background(), foreground()
    full = Image.alpha_composite(bg, fg)
    # eski Android (API<26) için: orta bölgeyi kırp, daha büyük göster
    c = int(W * 0.74); o = (W - c) // 2
    legacy = full.crop((o, o, o + c, o + c))

    dens_legacy = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
    dens_adapt = {"mdpi": 108, "hdpi": 162, "xhdpi": 216, "xxhdpi": 324, "xxxhdpi": 432}
    for d in dens_legacy:
        base = os.path.join(OUT, f"mipmap-{d}")
        s = dens_legacy[d]
        save(rounded(legacy), os.path.join(base, "ic_launcher.png"), s)
        save(circle(legacy), os.path.join(base, "ic_launcher_round.png"), s)
        save(fg, os.path.join(base, "ic_launcher_foreground.png"), dens_adapt[d])
        save(bg, os.path.join(base, "ic_launcher_background.png"), dens_adapt[d])

    adaptive = ('<?xml version="1.0" encoding="utf-8"?>\n'
                '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
                '    <background android:drawable="@mipmap/ic_launcher_background"/>\n'
                '    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n'
                '</adaptive-icon>\n')
    any_dir = os.path.join(OUT, "mipmap-anydpi-v26"); os.makedirs(any_dir, exist_ok=True)
    for n in ("ic_launcher.xml", "ic_launcher_round.xml"):
        open(os.path.join(any_dir, n), "w").write(adaptive)

    # Açılış (splash) arka planı: dikey degrade -> her ekran oranında bozulmadan gerilir
    sp = vgrad(64, "#0a1128", "#030712").resize((256, 512), Image.BILINEAR)
    sp_path = os.path.join(HERE, "splash.png"); sp.convert("RGB").save(sp_path, optimize=True)

    # Play Store / önizleme
    save(rounded(full, 0.2), os.path.join(HERE, "logo-512.png"), 512)
    save(full, os.path.join(HERE, "icon-1024.png"), 1024)

main()
print("ok")
