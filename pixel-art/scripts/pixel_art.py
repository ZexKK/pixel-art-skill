"""Native-resolution pixel drawing. Coordinates and rectangle endpoints are inclusive."""
import json
import re
from hashlib import sha256
from pathlib import Path
from types import MappingProxyType

from PIL import Image, ImageDraw

CLEAR = (0, 0, 0, 0)


def positive(value):
    if type(value) is not int or value < 1:
        raise ValueError(f"Expected a positive integer, got {value!r}")
    return value


def validate(image, size, palette, limit, transparent=True):
    if image.mode != "RGBA" or image.size != size:
        raise ValueError(f"Expected RGBA {size}, got {image.mode} {image.size}")
    counts = image.getcolors(image.width * image.height)
    colors = {color for count, color in counts}
    if transparent and CLEAR not in colors:
        raise ValueError("Missing transparent background")
    colors.discard(CLEAR)
    if not colors or any(color[3] != 255 for color in colors):
        raise ValueError("Empty image or non-binary/noncanonical transparency")
    if len(colors) > positive(limit):
        raise ValueError(f"{len(colors)} visible colors exceed {limit}")
    outside = colors.difference(palette.values())
    if outside:
        raise ValueError(f"Off-palette pixels: {outside}")
    transparent_pixels = sum(count for count, color in counts if color == CLEAR)
    return {"size": size, "colors": len(colors), "transparent_pixels": transparent_pixels}


class Canvas:
    @classmethod
    def from_png(cls, path, palette=None):
        """Load a single native sprite without resampling or remapping colors."""
        with Image.open(path, formats=["PNG"]) as source:
            if source.n_frames != 1:
                raise ValueError("Load animation frames separately")
            image = source.convert("RGBA")
        if palette is None:
            entries = image.getcolors(257)
            if entries is None:
                raise ValueError("Supply the project palette for large color sets")
            colors = sorted(color for _, color in entries if color != CLEAR)
            palette = {chr(0x100 + i): "#" + bytes(color[:3]).hex()
                       for i, color in enumerate(colors)}
        canvas = cls(*image.size, palette)
        canvas.paste(0, 0, image, replace=True)
        return canvas

    def __init__(self, width, height, palette):
        self.size = positive(width), positive(height)
        colors = {".": CLEAR}
        for key, code in palette.items():
            if len(key) != 1 or key == "." or not re.fullmatch("#[0-9a-fA-F]{6}", code):
                raise ValueError(f"Invalid palette entry {key!r}: {code}")
            colors[key] = (*bytes.fromhex(code[1:]), 255)
        self.palette = MappingProxyType(colors)
        self.layers = {}
        self.layer("base")

    def layer(self, name):
        if name not in self.layers:
            self.layers[name] = Image.new("RGBA", self.size, CLEAR)
        self.active = self.layers[name]
        self.draw = ImageDraw.Draw(self.active)

    def render(self):
        result = Image.new("RGBA", self.size, CLEAR)
        for layer in self.layers.values():
            result.alpha_composite(layer)
        return result

    def point(self, x, y):
        width, height = self.size
        if type(x) is not int or type(y) is not int or not (0 <= x < width and 0 <= y < height):
            raise ValueError(f"Invalid pixel {(x, y)} for {self.size}")
        return x, y

    def box(self, bounds):
        x, y, right, bottom = bounds
        self.point(x, y)
        self.point(right, bottom)
        if right < x or bottom < y:
            raise ValueError("Reversed selection")
        return x, y, right, bottom

    def read(self, x, y):
        return self.active.getpixel(self.point(x, y))

    def pixel(self, x, y, key):
        self.active.putpixel(self.point(x, y), self.palette[key])

    def erase(self, x, y):
        self.pixel(x, y, ".")

    def stamp(self, x, y, rows):
        if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
            raise ValueError("Expected rectangular rows")
        self.box((x, y, x + len(rows[0]) - 1, y + len(rows) - 1))
        for dy, row in enumerate(rows):
            for dx, key in enumerate(row):
                if key != ".":
                    self.pixel(x + dx, y + dy, key)

    def line(self, start, end, key):
        self.draw.line([self.point(*start), self.point(*end)], fill=self.palette[key])

    def rect(self, bounds, key, solid=True):
        color = self.palette[key]
        self.draw.rectangle(self.box(bounds), outline=color, fill=color if solid else None)

    def circle(self, x, y, radius, key, solid=True):
        self.point(x, y)
        if type(radius) is not int or radius < 0:
            raise ValueError("Expected nonnegative integer radius")
        if radius == 0:
            return self.pixel(x, y, key)
        bounds = self.box((x - radius, y - radius, x + radius, y + radius))
        color = self.palette[key]
        self.draw.ellipse(bounds, outline=color, fill=color if solid else None)

    def polygon(self, points, key, solid=True):
        if len(points) < 3:
            raise ValueError("Polygon requires three or more vertices")
        color = self.palette[key]
        vertices = [self.point(*point) for point in points]
        self.draw.polygon(vertices, outline=color, fill=color if solid else None)

    def fill(self, x, y, key):
        ImageDraw.floodfill(self.active, self.point(x, y), self.palette[key])

    def select(self, bounds):
        x, y, right, bottom = self.box(bounds)
        return self.active.crop((x, y, right + 1, bottom + 1))

    def paste(self, x, y, selection, replace=False):
        self.box((x, y, x + selection.width - 1, y + selection.height - 1))
        colors = selection.getcolors(selection.width * selection.height)
        if selection.mode != "RGBA" or any(color not in self.palette.values() for _, color in colors):
            raise ValueError("Incompatible selection")
        self.active.paste(selection, (x, y), None if replace else selection)

    def mirror(self, bounds, vertical=False):
        flip = Image.Transpose.FLIP_TOP_BOTTOM if vertical else Image.Transpose.FLIP_LEFT_RIGHT
        self.paste(*bounds[:2], self.select(bounds).transpose(flip), replace=True)


def save_checked(image, path):
    image.save(path, format="PNG")
    with Image.open(path) as saved:
        if saved.mode != image.mode or saved.size != image.size or saved.tobytes() != image.tobytes():
            raise ValueError(f"PNG round trip failed: {path}")


class Sprite:
    def __init__(self, name, canvas, limit, transparent=True):
        if not re.fullmatch("[a-z][a-z0-9_]*", name):
            raise ValueError("Use a lowercase asset identifier")
        self.name = name
        self.canvas = canvas
        self.limit = positive(limit)
        self.transparent = transparent
        self.frames = []

    def capture(self, ms=100):
        self.frames.append((self.canvas.render(), positive(ms)))

    def build(self, root, scale=12, export=False):
        if not self.frames:
            raise ValueError("Capture at least one frame")
        positive(scale)
        root = Path(root)
        review = root / "review"
        assets = root / "assets"
        if review.resolve() == assets.resolve():
            raise ValueError("Separate review and assets directories")
        review.mkdir(parents=True, exist_ok=True)
        (review / ".gdignore").touch()
        width, height = self.canvas.size
        count = len(self.frames)
        sheet = Image.new("RGBA", (width * count, height))
        metadata = {"hframes": count, "vframes": 1, "frames": []}
        outputs = {}
        frame_checks = []
        for index, (frame, duration) in enumerate(self.frames):
            frame_checks.append(validate(frame, self.canvas.size, self.canvas.palette,
                                         self.limit, self.transparent))
            left = width * index
            sheet.paste(frame, (left, 0))
            filename = f"{self.name}_{index:02}.png" if count > 1 else f"{self.name}.png"
            outputs[filename] = frame
            metadata["frames"].append({"file": filename, "duration_ms": duration,
                                       "region": [left, 0, width, height]})
        report = validate(sheet, (width * count, height), self.canvas.palette,
                          self.limit, self.transparent)
        if count > 1:
            outputs[f"{self.name}_sheet.png"] = sheet
        preview = sheet.resize((sheet.width * scale, height * scale), Image.Resampling.NEAREST)
        checks = {f"{self.name}_native.png": sheet, f"{self.name}_x{scale}.png": preview}
        if not export:
            for filename, image in checks.items():
                save_checked(image, review / filename)
            return report
        for filename, image in checks.items():
            with Image.open(review / filename) as reviewed:
                if reviewed.mode != "RGBA" or reviewed.size != image.size or reviewed.tobytes() != image.tobytes():
                    raise ValueError("Pixels changed. Regenerate and inspect both previews.")
        assets.mkdir(parents=True, exist_ok=True)
        for filename, image in outputs.items():
            save_checked(image, assets / filename)
        if count > 1:
            path = assets / f"{self.name}.json"
            path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
        audit = {
            "asset": self.name, "status": "pass", "sheet": report, "frames": frame_checks,
            "visible_color_limit": self.limit, "palette_match": True, "binary_alpha": True,
            "transparent_required": self.transparent, "preview_scale": scale,
            "png_sha256": {name: sha256((assets / name).read_bytes()).hexdigest()
                           for name in outputs},
        }
        path = review / f"{self.name}_validation.json"
        path.write_text(json.dumps(audit, indent=2), encoding="utf-8")
        return report
