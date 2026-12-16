"""Check published links, self-contained skill resources, and demo reproducibility.

This checks files and pixels, not visual quality or Godot engine behavior.
"""
import json
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "pixel-art"
sys.path.insert(0, str(SKILL / "scripts"))

from examples import ace, sentinel


def check_links():
    documents = sorted(ROOT.glob("*.md"))
    documents += sorted(SKILL.rglob("*.md"))
    documents += sorted((ROOT / ".github").rglob("*.md"))
    count = 0
    for document in documents:
        text = document.read_text(encoding="utf-8")
        for target in re.findall(r"\[[^\]\n]*\]\(([^)\s]+)\)", text):
            link = urlsplit(target)
            if link.scheme or link.netloc or not link.path:
                continue
            path = (document.parent / unquote(link.path)).resolve()
            boundary = SKILL if document.is_relative_to(SKILL) else ROOT
            if not path.is_relative_to(boundary) or not path.exists():
                raise AssertionError(f"Invalid local link in {document.relative_to(ROOT)}: {target}")
            count += 1
    for required in ("SKILL.md", "LICENSE", "requirements.txt", "agents/openai.yaml"):
        if not (SKILL / required).is_file():
            raise AssertionError(f"Missing standalone skill file: {required}")
    if (SKILL / "LICENSE").read_bytes() != (ROOT / "LICENSE").read_bytes():
        raise AssertionError("Root and standalone skill licenses differ")
    print(f"Local links and standalone skill resources passed ({count} links).")


def check_examples():
    published = ROOT / "demo"
    expected = {path.relative_to(published)
                for folder in (published / "assets", published / "review")
                for path in folder.rglob("*")
                if path.suffix in (".png", ".json") and not path.name.endswith("_validation.json")}
    with TemporaryDirectory() as directory:
        rebuilt = Path(directory)
        for sprite in (ace(), sentinel()):
            sprite.build(rebuilt)
            # Export is exercised for regression comparison, without claiming visual approval.
            sprite.build(rebuilt, export=True)
        actual = {path.relative_to(rebuilt) for path in rebuilt.rglob("*")
                  if path.suffix in (".png", ".json") and not path.name.endswith("_validation.json")}
        if actual != expected:
            raise AssertionError(f"Demo files differ: missing={expected - actual}, extra={actual - expected}")
        for relative in sorted(expected):
            original = published / relative
            generated = rebuilt / relative
            if relative.suffix == ".png":
                with Image.open(original) as first, Image.open(generated) as second:
                    if (first.mode != "RGBA" or second.mode != "RGBA"
                            or first.size != second.size or first.tobytes() != second.tobytes()):
                        raise AssertionError(f"Demo pixels differ: {relative}")
            elif json.loads(original.read_text(encoding="utf-8")) != json.loads(
                    generated.read_text(encoding="utf-8")):
                raise AssertionError(f"Demo metadata differs: {relative}")
    print(f"Published demo pixels and metadata reproduced ({len(expected)} files).")


if __name__ == "__main__":
    check_links()
    check_examples()
