"""Exercise pixel semantics, validation failures and lossless sheet export."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageOps

from examples import PALETTE, ace, sentinel
from pixel_art import Canvas, CLEAR, Sprite, validate
from reference import RedrawRequired, extract, matrix


def reject(action):
    try:
        action()
    except ValueError:
        return
    raise AssertionError("Invalid operation succeeded")


def check_pixels():
    canvas = Canvas(8, 8, {"r": "#ff0000", "b": "#0000ff"})
    red = canvas.palette["r"]
    blue = canvas.palette["b"]
    assert canvas.read(0, 0) == CLEAR
    canvas.rect((1, 1, 6, 6), "r", solid=False)
    canvas.fill(2, 2, "b")
    assert canvas.read(2, 2) == blue and canvas.read(0, 0) == CLEAR
    canvas.layer("front")
    canvas.line((1, 1), (6, 6), "r")
    canvas.erase(3, 3)
    assert canvas.read(3, 3) == CLEAR and canvas.render().getpixel((3, 3)) == blue
    canvas.circle(3, 3, 2, "b", solid=False)
    assert canvas.read(3, 1) == blue and canvas.read(3, 3) == CLEAR
    canvas.polygon([(0, 0), (4, 0), (0, 4)], "r")
    assert canvas.read(1, 2) == red
    canvas.stamp(6, 0, ["rb", ".."])
    canvas.mirror((6, 0, 7, 1), vertical=True)
    canvas.paste(0, 6, canvas.select((6, 0, 7, 1)))
    assert canvas.read(6, 0) == CLEAR and canvas.read(1, 7) == blue
    reject(lambda: canvas.pixel(-1, 0, "r"))
    reject(lambda: canvas.circle(3, 3, 1.5, "r"))
    reject(lambda: canvas.stamp(7, 7, ["rb"]))
    image = canvas.render()
    reject(lambda: validate(image, (7, 8), canvas.palette, 2))
    reject(lambda: validate(image, canvas.size, canvas.palette, 1))
    for color in (CLEAR, red, (0, 0, 0, 127), (0, 255, 0, 255)):
        invalid = Image.new("RGBA", canvas.size, color)
        if color not in (CLEAR, red):
            invalid.putpixel((0, 0), CLEAR)
        reject(lambda: validate(invalid, canvas.size, canvas.palette, 2))


def check_export(root):
    animation = sentinel()
    animation.build(root)
    assert not (root / "assets").exists()
    animation.build(root, export=True)
    assets = root / "assets"
    audit = json.loads((root / "review/sentinel_validation.json").read_text())
    assert len(audit["frames"]) == 4 and audit["sheet"]["size"] == [96, 24]
    metadata = json.loads((assets / "sentinel.json").read_text())
    assert [entry["duration_ms"] for entry in metadata["frames"]] == [1350, 70, 90, 70]
    with Image.open(assets / "sentinel_sheet.png") as sheet:
        assert sheet.size == (96, 24)
        for entry in metadata["frames"]:
            x, y, width, height = entry["region"]
            cell = sheet.crop((x, y, x + width, y + height))
            with Image.open(assets / entry["file"]) as frame:
                assert frame.size == (24, 24) and cell.tobytes() == frame.tobytes()
        with Image.open(root / "review/sentinel_x12.png") as preview:
            assert preview.size == (1152, 288)
            for y in range(preview.height):
                for x in range(preview.width):
                    assert preview.getpixel((x, y)) == sheet.getpixel((x // 12, y // 12))
    changed = Sprite("sentinel", animation.canvas, 12)
    animation.canvas.pixel(0, 0, "R")
    for _ in range(4):
        changed.capture()
    reject(lambda: changed.build(root, export=True))


def check_references(root):
    original = ace().canvas.render()
    path = root / "reference.png"
    original.save(path)
    edited = Canvas.from_png(path, PALETTE)
    assert Canvas.from_png(path).render().tobytes() == original.tobytes()
    edited.pixel(6, 7, "Y")
    changed = [(x, y) for y in range(16) for x in range(16)
               if edited.read(x, y) != original.getpixel((x, y))]
    assert changed == [(6, 7)]
    reject(lambda: Canvas.from_png(path, {"K": PALETTE["K"]}))
    # Synthetic corruption only. None of these enlarged inputs are game assets.
    for method in (Image.Resampling.NEAREST, Image.Resampling.BILINEAR, Image.Resampling.BICUBIC):
        enlarged = original.resize((128, 128), method)
        padded = ImageOps.expand(enlarged, (4, 5, 2, 1))
        padded.putpixel((55, 64), (0, 255, 0, 255))
        padded.save(path)
        recovered, info = extract(path, PALETTE, crop=(2, 2, 134, 134))
        assert info["scale"] == 8 and info["origin"] == [4, 5], info
        assert info["estimated"] and recovered.render().tobytes() == original.tobytes()
        frozen = matrix(recovered)
        rebuilt = Canvas(16, 16, frozen["palette"])
        rebuilt.stamp(0, 0, frozen["rows"])
        assert rebuilt.render().tobytes() == original.tobytes()
    matte = Image.new("RGB", original.size, "#00ff00")
    matte.paste(original, mask=original)
    jpeg = root / "compressed.jpg"
    matte.resize((128, 128), Image.Resampling.NEAREST).save(jpeg, quality=82)
    repaired, info = extract(jpeg, PALETTE, background="#00ff00", tolerance=60)
    assert info["quantized_cells"] and repaired.render().tobytes() == original.tobytes()
    Image.new("RGB", (64, 64), "white").save(path)
    try:
        extract(path, PALETTE)
    except RedrawRequired:
        return
    raise AssertionError("Missing Redraw fallback for unidentifiable grid")


if __name__ == "__main__":
    check_pixels()
    with TemporaryDirectory() as directory:
        check_export(Path(directory))
        check_references(Path(directory))
    print("Pixel, validation, review, animation, extraction and editing checks passed.")
