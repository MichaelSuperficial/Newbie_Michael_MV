# -*- coding: utf-8 -*-
"""Генерация всех изображений для задания 8-6 (без интернета)."""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_REG = r"C:\Windows\Fonts\arial.ttf"


def font(size, bold=True):
    path = FONT_BOLD if bold else FONT_REG
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def gradient(size, top, bottom, horizontal=False):
    w, h = size
    t = np.linspace(0, 1, h if not horizontal else w)[:, None]
    if horizontal:
        t = t.T
    arr = np.zeros((h, w, 3), dtype=np.float32)
    for i in range(3):
        arr[..., i] = top[i] + (bottom[i] - top[i]) * t
    return Image.fromarray(arr.astype(np.uint8), "RGB")


def rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def make_photo(path, size=(600, 400), label="PHOTO JPG 600px",
               c1=(32, 78, 160), c2=(236, 106, 60), seed=1):
    w, h = size
    random.seed(seed)
    img = gradient(size, c1, c2)
    draw = ImageDraw.Draw(img, "RGBA")
    for i in range(14):
        r = random.randint(30, 110)
        x = random.randint(0, w)
        y = random.randint(0, h)
        col = (255, 255, 255, random.randint(18, 55))
        draw.ellipse([x - r, y - r, x + r, y + r], fill=col)
    # Солнце / акцентный круг
    draw.ellipse([w * 0.62, h * 0.10, w * 0.62 + 140, h * 0.10 + 140],
                 fill=(255, 214, 90, 230))
    # Силуэт гор
    draw.polygon([(0, h), (w * 0.22, h * 0.45), (w * 0.45, h),
                  (w * 0.45, h)], fill=(24, 32, 56, 220))
    draw.polygon([(w * 0.30, h), (w * 0.55, h * 0.55), (w * 0.80, h),
                  (w * 0.30, h)], fill=(15, 22, 40, 235))
    # Подпись
    bar_h = 52
    draw.rectangle([0, h - bar_h, w, h], fill=(10, 14, 24, 190))
    f = font(26)
    tw = draw.textlength(label, font=f)
    draw.text(((w - tw) / 2, h - bar_h + 12), label, font=f, fill=(255, 255, 255))
    img.save(path, "JPEG", quality=90, optimize=True)
    return path


def make_screenshot(path, size=(960, 640)):
    w, h = size
    img = Image.new("RGB", size, (226, 232, 240))
    draw = ImageDraw.Draw(img)
    # Рабочий стол
    for y in range(h):
        t = y / h
        draw.line([(0, y), (w, y)],
                  fill=(int(30 + 20 * t), int(41 + 30 * t), int(59 + 40 * t)))
    # Окно приложения
    win = [70, 60, w - 70, h - 70]
    draw.rounded_rectangle(win, radius=14, fill=(248, 250, 252),
                           outline=(15, 23, 42), width=2)
    # Заголовок окна
    draw.rounded_rectangle([win[0], win[1], win[2], win[1] + 46], radius=14,
                           fill=(30, 64, 175))
    draw.rectangle([win[0], win[1] + 30, win[2], win[1] + 46], fill=(30, 64, 175))
    for i, col in enumerate([(248, 113, 113), (250, 204, 21), (74, 222, 128)]):
        cx = win[0] + 24 + i * 24
        draw.ellipse([cx - 7, win[1] + 16, cx + 7, win[1] + 30], fill=col)
    f_title = font(17)
    draw.text((win[0] + 100, win[1] + 14), "Screenshot — demo window",
              font=f_title, fill=(255, 255, 255))
    # Боковая панель
    draw.rectangle([win[0] + 2, win[1] + 46, win[0] + 190, win[3] - 2],
                   fill=(226, 232, 240))
    draw.line([(win[0] + 190, win[1] + 46), (win[0] + 190, win[3] - 2)],
              fill=(148, 163, 184), width=2)
    f_menu = font(15, bold=False)
    for i, item in enumerate(["Dashboard", "Projects", "Reports", "Settings"]):
        y = win[1] + 78 + i * 40
        if i == 0:
            draw.rounded_rectangle([win[0] + 14, y - 8, win[0] + 176, y + 24],
                                   radius=6, fill=(59, 130, 246))
            col = (255, 255, 255)
        else:
            col = (30, 41, 59)
        draw.text((win[0] + 26, y), item, font=f_menu, fill=col)
    # Контент: карточки
    cards = [(220, 140), (470, 140), (720, 140)]
    f_num = font(30)
    for i, (cx, cy) in enumerate(cards):
        draw.rounded_rectangle([cx, cy, cx + 190, cy + 110], radius=10,
                               fill=(255, 255, 255), outline=(203, 213, 225),
                               width=2)
        draw.rectangle([cx, cy, cx + 190, cy + 8], fill=(59, 130, 246))
        draw.text((cx + 18, cy + 26), f"{i + 1} 428", font=f_num,
                  fill=(15, 23, 42))
        draw.text((cx + 18, cy + 70), "visitors today", font=f_menu,
                  fill=(100, 116, 139))
    # График
    gx0, gy0, gx1, gy1 = 220, 300, 900, 520
    draw.rounded_rectangle([gx0, gy0, gx1, gy1], radius=10, fill=(255, 255, 255),
                           outline=(203, 213, 225), width=2)
    pts = []
    for i in range(9):
        x = gx0 + 25 + i * (gx1 - gx0 - 50) / 8
        y = gy1 - 40 - (math.sin(i * 0.9) * 0.5 + 0.5) * 120 - i * 4
        pts.append((x, y))
    draw.line(pts, fill=(37, 99, 235), width=4, joint="curve")
    for x, y in pts:
        draw.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(37, 99, 235))
    # Подпись-требование
    draw.rounded_rectangle([300, 545, 660, 600], radius=8, fill=(15, 23, 42))
    f_shot = font(26)
    tw = draw.textlength("SCREENSHOT PNG", font=f_shot)
    draw.text((480 - tw / 2, 558), "SCREENSHOT PNG", font=f_shot,
              fill=(255, 255, 255))
    img.save(path, "PNG", optimize=True)
    return path


def make_gif(path, size=(480, 320), frames=6):
    w, h = size
    images = []
    for idx in range(frames):
        phase = idx / frames
        hue = (phase * 360)
        # HSV -> RGB для фона
        r = int(128 + 100 * math.sin(math.radians(hue)))
        g = int(120 + 90 * math.sin(math.radians(hue + 120)))
        b = int(140 + 90 * math.sin(math.radians(hue + 240)))
        img = Image.new("RGB", size, (max(0, r), max(0, g), max(0, b)))
        draw = ImageDraw.Draw(img, "RGBA")
        # Движущиеся круги
        for k in range(5):
            ang = math.radians(phase * 360 + k * 72)
            x = w / 2 + math.cos(ang) * 120
            y = h / 2 + math.sin(ang) * 80
            rad = 26 + 8 * math.sin(ang * 2)
            draw.ellipse([x - rad, y - rad, x + rad, y + rad],
                         fill=(255, 255, 255, 110))
        # Прыгающий шар
        bx = 50 + phase * (w - 100)
        by = h - 70 - abs(math.sin(phase * math.pi * 2)) * 110
        draw.ellipse([bx - 28, by - 28, bx + 28, by + 28],
                     fill=(255, 214, 90, 255), outline=(20, 20, 30, 255), width=3)
        # Рамка
        draw.rectangle([3, 3, w - 4, h - 4], outline=(255, 255, 255, 220), width=4)
        f = font(30)
        label = "ANIMATION GIF"
        tw = draw.textlength(label, font=f)
        draw.rectangle([w / 2 - tw / 2 - 14, 14, w / 2 + tw / 2 + 14, 56],
                       fill=(15, 23, 42, 170))
        draw.text((w / 2 - tw / 2, 20), label, font=f, fill=(255, 255, 255))
        images.append(img)
    images[0].save(path, "GIF", save_all=True, append_images=images[1:],
                   duration=220, loop=0, optimize=True, disposal=2)
    return path


def make_large(path, size=(1600, 1000)):
    w, h = size
    rng = np.random.default_rng(42)
    # Плавный градиент
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[..., 0] = 40 + 180 * (xx / w)
    arr[..., 1] = 90 + 120 * (yy / h)
    arr[..., 2] = 170 - 100 * (yy / h)
    # Волны
    arr[..., 0] += 45 * np.sin(xx / 90) * np.cos(yy / 120)
    arr[..., 1] += 35 * np.sin((xx + yy) / 110)
    arr[..., 2] += 30 * np.cos(xx / 70)
    # Сильный шум — делает JPEG тяжёлым
    arr += rng.normal(0, 26, (h, w, 3))
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr, "RGB")
    draw = ImageDraw.Draw(img, "RGBA")
    # Геометрические фигуры
    draw.ellipse([w - 480, -140, w + 140, 480], fill=(255, 214, 90, 140))
    draw.polygon([(0, h), (360, 420), (720, h)], fill=(16, 24, 48, 150))
    draw.polygon([(500, h), (900, 520), (1300, h)], fill=(10, 18, 38, 170))
    # Текстовая плашка
    draw.rectangle([0, h - 110, w, h], fill=(8, 12, 24, 205))
    f = font(54)
    label = "LARGE IMAGE 1600px"
    tw = draw.textlength(label, font=f)
    draw.text(((w - tw) / 2, h - 88), label, font=f, fill=(255, 255, 255))
    f2 = font(24, bold=False)
    sub = "1600 x 1000 px — heavy JPEG for the Layout Shift experiment"
    tw2 = draw.textlength(sub, font=f2)
    draw.text(((w - tw2) / 2, h - 148), sub, font=f2, fill=(226, 232, 240))
    # Подбираем качество, чтобы файл весил 1–2 МБ
    best = None
    for q in (94, 92, 90, 88, 86, 84, 96, 98):
        img.save(path, "JPEG", quality=q, optimize=False, subsampling=0)
        size_bytes = os.path.getsize(path)
        if 1_000_000 <= size_bytes <= 2_100_000:
            best = (q, size_bytes)
            break
        if size_bytes < 1_000_000:
            best = (q, size_bytes)
    return best


def make_day(path, idx, title, c1, c2):
    w, h = 800, 600
    img = gradient((w, h), c1, c2)
    draw = ImageDraw.Draw(img, "RGBA")
    random.seed(100 + idx)
    # Декоративные "облака"/круги
    for _ in range(12):
        r = random.randint(40, 130)
        x = random.randint(0, w)
        y = random.randint(0, h)
        draw.ellipse([x - r, y - r, x + r, y + r],
                     fill=(255, 255, 255, random.randint(12, 38)))
    # Линия горизонта и "пейзаж"
    draw.polygon([(0, h), (200, h * 0.52), (420, h), ], fill=(18, 26, 46, 170))
    draw.polygon([(280, h), (560, h * 0.40), (w, h)], fill=(12, 20, 38, 190))
    draw.ellipse([w - 230, 40, w - 90, 180], fill=(255, 224, 130, 210))
    # Подпись
    draw.rectangle([0, h - 92, w, h], fill=(8, 12, 24, 190))
    f = font(34)
    label = f"DAY {idx} — {title}"
    tw = draw.textlength(label, font=f)
    draw.text(((w - tw) / 2, h - 62), label, font=f, fill=(255, 255, 255))
    img.save(path, "JPEG", quality=88, optimize=True)
    return path


def write_svg(path):
    svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 240 240" role="img" aria-label="Логотип PhotoLab">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#2563eb"/>
      <stop offset="1" stop-color="#ec4899"/>
    </linearGradient>
    <linearGradient id="ring" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fde68a"/>
      <stop offset="1" stop-color="#f59e0b"/>
    </linearGradient>
  </defs>
  <rect x="8" y="8" width="224" height="224" rx="48" fill="url(#bg)"/>
  <circle cx="120" cy="100" r="52" fill="url(#ring)"/>
  <circle cx="120" cy="100" r="24" fill="#1e293b"/>
  <path d="M70 168 L120 120 L170 168 Z" fill="#ffffff" opacity="0.92"/>
  <path d="M96 168 L120 142 L144 168 Z" fill="#1e293b" opacity="0.55"/>
  <text x="120" y="208" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="22" font-weight="700" fill="#ffffff">PhotoLab</text>
</svg>
'''
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    return path


def main():
    make_photo(os.path.join(BASE, "photo.jpg"), (600, 400),
               "PHOTO JPG 600px", (28, 70, 150), (232, 108, 58), seed=7)
    make_screenshot(os.path.join(BASE, "screenshot.png"))
    write_svg(os.path.join(BASE, "logo.svg"))
    make_gif(os.path.join(BASE, "animation.gif"))
    best = make_large(os.path.join(BASE, "large.jpg"))
    print("large.jpg quality/size:", best)
    days = [
        ("Утро", (240, 180, 90), (120, 80, 160)),
        ("Прогулка", (40, 130, 180), (200, 240, 220)),
        ("Кофе", (110, 70, 50), (220, 190, 150)),
        ("Работа", (30, 60, 120), (80, 140, 200)),
        ("Закат", (250, 120, 70), (80, 40, 100)),
        ("Вечер", (15, 25, 55), (70, 100, 170)),
    ]
    for i, (title, c1, c2) in enumerate(days, start=1):
        make_day(os.path.join(BASE, f"day-{i}.jpg"), i, title, c1, c2)
    print("done")


if __name__ == "__main__":
    main()
