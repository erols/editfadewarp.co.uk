#!/usr/bin/env python3
"""One-shot: pull images off the live WordPress site, resize, write webp + jpg.

Run once from the project root:  python3 tools/fetch_assets.py
Dev-time only. Never runs in production.
"""
import os
import urllib.request
from io import BytesIO

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UP = "https://editfadewarp.co.uk/wp-content/uploads"

COVERS = {
    "blood-town": f"{UP}/2022/11/Blood-Town-S2-Logo.png",
    "changing-places": f"{UP}/2022/11/Changing-Places-Podcast-Cover.jpeg",
    "the-open-div": f"{UP}/2022/11/The-Open-Div-Podcast.jpeg",
    "the-celtic-ride": f"{UP}/2022/11/The-Celtic-Ride-Podcast.jpeg",
    "fairways-to-leadership": f"{UP}/2022/11/Fairways-To-Leadership-Podcast.png",
    "e17-art-trail": f"{UP}/2022/11/E17-Art-Trail.jpg",
    "moms-get-it-done": f"{UP}/2022/11/Moms-Get-It-Done-Podcast.jpeg",
    "cedar-lewisohn-stories": f"{UP}/2022/11/Cedar-Lewisohn-Stories.jpg",
    "designed-for-learning": f"{UP}/2022/11/Designed-for-Learning-Podcast.jpeg",
    "pipelines-turbines": f"{UP}/2022/11/Pipelines-Turbines-Podcast.jpeg",
    "wisconsin-legends": f"{UP}/2022/11/Wisconsin-Legends.jpeg",
    "built-tough": f"{UP}/2022/12/BUILT-TOUGH_FINAL_3000px_300ppp.jpeg",
    "in-between-charges": f"{UP}/2024/01/In-between-Charges.jpg",
}

PORTRAIT = f"{UP}/2022/10/PXL_20220724_191303189.PORTRAIT-2-copy.jpg"
# Placeholder hero. Replace with Engin's own mic/desk photograph before launch.
HERO = "https://images.unsplash.com/photo-1589903308904-1010c2294adc?w=1600&q=80"


def grab(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return Image.open(BytesIO(resp.read())).convert("RGB")


def square(img, size):
    side = min(img.size)
    left = (img.width - side) // 2
    top = (img.height - side) // 2
    img = img.crop((left, top, left + side, top + side))
    return img.resize((size, size), Image.LANCZOS)


def write(img, out_no_ext):
    os.makedirs(os.path.dirname(out_no_ext), exist_ok=True)
    img.save(f"{out_no_ext}.webp", "WEBP", quality=82, method=6)
    img.save(f"{out_no_ext}.jpg", "JPEG", quality=84, optimize=True, progressive=True)
    print(f"  wrote {os.path.relpath(out_no_ext, ROOT)}.{{webp,jpg}}")


def main():
    print("covers:")
    for slug, url in COVERS.items():
        write(square(grab(url), 600), os.path.join(ROOT, "assets", "covers", slug))

    print("portrait:")
    write(square(grab(PORTRAIT), 900), os.path.join(ROOT, "assets", "portrait"))

    print("hero:")
    hero = grab(HERO)
    target_w, target_h = 1400, 1600
    scale = max(target_w / hero.width, target_h / hero.height)
    hero = hero.resize((round(hero.width * scale), round(hero.height * scale)), Image.LANCZOS)
    left = (hero.width - target_w) // 2
    top = (hero.height - target_h) // 2
    write(hero.crop((left, top, left + target_w, top + target_h)),
          os.path.join(ROOT, "assets", "hero"))


if __name__ == "__main__":
    main()
