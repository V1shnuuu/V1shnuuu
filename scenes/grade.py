"""Turn a raw render into art/<name>.webp: neon bloom, vignette and a touch of film grain."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ART = Path(__file__).resolve().parent.parent / "art"


def grade(source):
    picture = Image.open(source).convert("RGB")
    pixels = np.asarray(picture, dtype=np.float32) / 255
    width, height = picture.size
    bright = pixels * np.clip((pixels.max(axis=2, keepdims=True) - 0.62) / 0.38, 0, 1)
    glow = np.zeros_like(pixels)
    for radius, weight in ((0.004, 0.35), (0.014, 0.30), (0.045, 0.26)):
        blurred = Image.fromarray((bright * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(width * radius))
        glow += np.asarray(blurred, dtype=np.float32) / 255 * weight
    average = glow.mean(axis=2, keepdims=True)
    glow = np.clip(average + (glow - average) * 1.8, 0, 1)
    pixels = 1 - (1 - pixels) * (1 - glow)
    y, x = np.mgrid[0:height, 0:width]
    distance = np.hypot((x / width - 0.5) * 1.15, (y / height - 0.5) * 1.05)
    pixels *= (1 - 0.55 * np.clip(distance - 0.32, 0, 1) ** 1.3)[..., None]
    pixels += np.random.default_rng(1).normal(0, 0.008, (height, width, 1))
    ART.mkdir(exist_ok=True)
    Image.fromarray((np.clip(pixels, 0, 1) * 255).astype(np.uint8)).save(ART / f"{Path(source).stem}.webp", quality=90, method=6)


if __name__ == "__main__":
    for path in sys.argv[1:]:
        grade(path)
