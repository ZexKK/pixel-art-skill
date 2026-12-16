"""Recover candidate square grids from already pixelated artwork only."""
from math import cos, hypot, sin, tau, atan2
from statistics import median_low

from PIL import Image, ImageOps

from pixel_art import Canvas, CLEAR, positive


class RedrawRequired(ValueError):
    """Stop extraction. Inspect the reference and draw on a new canvas."""


def edge_profile(image, interpolated):
    # Premultiplied channels suppress hidden RGB noise at transparent edges.
    pixels = image.load()
    profile = [0] * image.width
    margin = max(1, image.width // 14) if interpolated else 1
    for y in range(0, image.height, max(1, image.height // 192)):
        previous = pixels[margin - 1, y]
        for x in range(margin, image.width - margin + 1):
            current = pixels[x, y]
            if interpolated and x < image.width - 1:
                following = pixels[x + 1, y]
                contrast = max(abs(a - 2*b + c) for a, b, c in zip(previous, current, following))
                if contrast >= 4:
                    profile[x] += contrast ** 2
            elif current != previous:
                contrast = max(abs(a - b) for a, b in zip(previous, current))
                if contrast >= 7:
                    profile[x] += contrast ** 2
            previous = current
    return profile


def phase(profile, step):
    weights = [0] * step
    for index, energy in enumerate(profile):
        weights[index % step] += energy
    total = sum(weights)
    if not total:
        return 0, 0
    real = sum(weight * cos(tau * i / step) for i, weight in enumerate(weights))
    imag = sum(weight * sin(tau * i / step) for i, weight in enumerate(weights))
    offset = atan2(imag, real) * step / tau
    return offset, hypot(real, imag) / total


def detect_grid(image, max_scale=64, interpolated=False):
    premultiplied = image.convert("RGBa")
    horizontal = edge_profile(premultiplied, interpolated)
    vertical = edge_profile(premultiplied.transpose(Image.Transpose.TRANSPOSE), interpolated)
    candidates = []
    for step in range(2, min(positive(max_scale), min(image.size) // 4) + 1):
        x, sx = phase(horizontal, step)
        y, sy = phase(vertical, step)
        threshold = 0.8 if step == 2 else 0.55
        if min(sx, sy) < threshold or (interpolated and step < 3):
            continue
        # A single prominent straight line is insufficient evidence for a grid.
        for profile, offset in ((horizontal, x), (vertical, y)):
            radius = step // 4
            peaks = [sum(profile[max(0, i - radius):i + radius + 1])
                     for i in range(round(offset) % step, len(profile), step)]
            if sum(p > max(peaks) * 0.025 for p in peaks) < 3:
                break
        else:
            # Slope changes in interpolated art cluster at original pixel centers.
            shift = (step - 1) / 2 if interpolated else 0
            candidates.append((min(sx, sy), step, round(x - shift) % step,
                               round(y - shift) % step))
    if not candidates:
        if not interpolated:
            return detect_grid(image, max_scale, interpolated=True)
        raise RedrawRequired("Redraw: insufficient recurring edges on both axes")
    best = max(score for score, *_ in candidates)
    # Divisors of a true period also align with every edge.
    plausible = [item for item in candidates if item[0] >= best - 0.05]
    score, step, x, y = max(plausible, key=lambda item: item[1])
    if any(step % other for _, other, *_ in plausible):
        raise RedrawRequired("Redraw: competing grid periods")
    return step, x, y, round(score, 4), interpolated


def sample_cell(cell, interpolated):
    # Median of the cell interior rejects isolated specks and blended edges.
    margin = (cell.width - 1) // 2 if interpolated else cell.width // 4
    core = cell.crop((margin, margin, cell.width - margin, cell.height - margin))
    entries = core.getcolors(core.width * core.height)
    samples = [color for count, color in entries for _ in range(count)]
    visible = [color for color in samples if color[3] >= 128]
    if len(visible) * 2 <= len(samples):
        return CLEAR
    rgb = tuple(median_low(values) for values in zip(*visible))[:3]
    return (*rgb, 255)


def extract(path, palette, *, crop=None, background=None, tolerance=0, max_scale=64):
    """Return an editable native canvas and diagnostics. Crop uses PIL exclusive bounds."""
    with Image.open(path) as source:
        if getattr(source, "n_frames", 1) != 1:
            raise ValueError("Select one reference frame first")
        image = ImageOps.exif_transpose(source).convert("RGBA")
    if crop is None:
        crop = (0, 0, *image.size)
    left, top, right, bottom = crop
    if not all(type(n) is int for n in crop) or not (
        0 <= left < right <= image.width and 0 <= top < bottom <= image.height
    ):
        raise ValueError("Invalid crop")
    image = image.crop(crop)
    step, x, y, score, interpolated = detect_grid(image, max_scale)
    width = (image.width - x) // step
    height = (image.height - y) // step
    canvas = Canvas(width, height, palette)
    colors = {key: color for key, color in canvas.palette.items() if key != "."}
    if not colors or not 0 <= tolerance <= 255:
        raise ValueError("Supply a palette and tolerance in 0..255")
    if background is not None:
        background = Canvas(1, 1, {"b": background}).palette["b"]
    changed = 0
    for row in range(height):
        for column in range(width):
            px, py = x + column * step, y + row * step
            sample = sample_cell(image.crop((px, py, px + step, py + step)), interpolated)
            if sample == CLEAR:
                continue
            if background and max(abs(a - b) for a, b in zip(sample, background)) <= tolerance:
                continue
            nearest = min(colors, key=lambda key: squared_distance(colors[key], sample))
            changed += colors[nearest] != sample
            canvas.pixel(column, row, nearest)
    if canvas.render().getbbox() is None:
        raise RedrawRequired("Redraw: no visible subject after sampling")
    return canvas, {
        "mode": "Extract", "estimated": True, "scale": step, "crop": crop,
        "origin": [left + x, top + y], "size": canvas.size,
        "alignment": score, "interpolated": interpolated, "quantized_cells": changed,
        "discarded_margins": [x, y, image.width - x - width * step,
                              image.height - y - height * step],
    }


def squared_distance(first, second):
    return sum((a - b) ** 2 for a, b in zip(first, second))


def matrix(canvas):
    """Freeze an editable native snapshot independent of the reference image."""
    image = canvas.render()
    keys = {color: key for key, color in canvas.palette.items()}
    rows = ["".join(keys[image.getpixel((x, y))] for x in range(image.width))
            for y in range(image.height)]
    palette = {key: "#" + bytes(color[:3]).hex()
               for key, color in canvas.palette.items() if key != "."}
    return {"palette": palette, "rows": rows}
