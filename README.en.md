# Pixel Art Skill

[简体中文](README.md) · [Validation record](VALIDATION.md) · [Contributing](CONTRIBUTING.md) · [CI runs](https://github.com/ZexKK/pixel-art-skill/actions/workflows/check.yml)

A Codex skill for drawing pixel art at native resolution with Python and Pillow. It supports transparent sprites, exact pixel edits, reference-based redraws, grid extraction from enlarged pixel art, and sprite sheets for use in Godot projects.

Drawing uses an integer canvas and requires no image-generation model or image-generation API. The Python drawing tools work offline once dependencies are installed; using Codex itself requires access to Codex.

![16×16 ace of hearts, nearest-neighbor preview at 12×](demo/review/heart_ace_x12.png)
![Four-frame 24×24 sentinel, nearest-neighbor preview at 12×](demo/review/sentinel_x12.png)

## What it does

| Mode | Purpose |
| --- | --- |
| Create | Draw on a blank canvas using a prompt, dimensions, and project palette. |
| Redraw | Inspect a reference and redraw its defining features on the target grid. |
| Extract | Estimate the grid of enlarged pixel art and recover an editable matrix for review. |
| Edit | Load a native PNG and change specific pixels without resampling. |

The module includes layers, integer geometry, matrix brushes, selections, mirroring, animation frames, and palette validation. Generate native images and enlarged previews, inspect them, then export PNGs, a horizontal sprite sheet, and frame-duration JSON.

## Status and limits

This is an early-stage project maintained by [ZexKK](https://github.com/ZexKK), intended for developers creating small game assets with Codex. The Python modules can also be used directly. The repository includes reproducible examples and automated checks; broad adoption and Godot engine integration have not been established.

The tools validate pixels and files. Composition, reference interpretation, and visual review still require the user or Codex. Grid extraction is an estimate, not a guarantee of lossless recovery from arbitrary images. The skill and detailed API documentation are currently in Chinese.

## Install in Codex

Requires Python 3.10+ and Pillow 9.1+. Download and extract the repository ZIP, or clone it:

```bash
git clone https://github.com/ZexKK/pixel-art-skill.git
cd pixel-art-skill
```

Run the following from the repository root, preferably with your project's Python virtual environment activated.

Windows PowerShell:

```powershell
$codexDir = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$skillDir = Join-Path $codexDir 'skills/pixel-art'
if (Test-Path -LiteralPath $skillDir) { throw "Back up and move the existing directory first: $skillDir" }
New-Item -ItemType Directory -Force (Split-Path $skillDir -Parent) | Out-Null
Copy-Item -Recurse ./pixel-art $skillDir
python -m pip install -r "$skillDir/requirements.txt"
```

macOS / Linux:

```bash
(
  set -eu
  codex_dir="${CODEX_HOME:-$HOME/.codex}"
  skill_dir="$codex_dir/skills/pixel-art"
  if [ -e "$skill_dir" ] || [ -L "$skill_dir" ]; then
    printf 'Back up and move the existing directory first: %s\n' "$skill_dir" >&2
    exit 1
  fi
  mkdir -p "$codex_dir/skills"
  cp -R ./pixel-art "$skill_dir"
  python3 -m pip install -r "$skill_dir/requirements.txt"
)
```

These commands respect `CODEX_HOME` and stop if the target already exists. Install dependencies in the Python environment Codex will use, then start a new conversation:

```text
$pixel-art Draw a transparent 24×24 hovering enemy using at most 12 colors, with a four-frame blink animation.
```

On Windows, if `python` resolves to a Microsoft Store alias, use the path to your actual Python interpreter.

## Run and verify

```bash
python -m pip install -r requirements.txt
python -B pixel-art/scripts/check.py
python -B pixel-art/scripts/examples.py .validation/demo
python -B scripts/check_repository.py
```

On macOS / Linux, use `python3` if needed. Inspect the native images and enlarged previews in `.validation/demo/review/`. After visual approval:

```bash
python -B pixel-art/scripts/examples.py .validation/demo --export
```

The checks exercise pixel operations, invalid input rejection, palette and alpha constraints, sprite-sheet round trips, frame timing, extraction, and local edits. The repository check rebuilds the examples and compares their RGBA pixels and frame JSON with the published files; it also checks local Markdown links and self-contained skill resources. Automated checks do not establish visual quality or engine compatibility. See the [validation record](VALIDATION.md) for tested environments and remaining gaps.

## Resources and Godot

- [Skill entry point](pixel-art/SKILL.md)
- [Drawing API and Godot import notes](pixel-art/references/usage.md)
- [Reference redraw, extraction, and editing](pixel-art/references/reference.md)
- [Reproducible example source](pixel-art/scripts/examples.py)
- `demo/assets/`: native PNGs, sprite sheet, and frame metadata.
- `demo/review/`: native and nearest-neighbor previews.

The `pixel-art/` directory is independently installable and includes its dependency declaration and license. Use nearest-neighbor filtering and integer scaling in Godot. The JSON is companion frame data, not an automatically imported Godot animation resource; configure the animation manually or read it in project code. Godot engine behavior has not been tested.

## Contribute and license

[Report a bug or share feedback](https://github.com/ZexKK/pixel-art-skill/issues). See [CONTRIBUTING.md](CONTRIBUTING.md) for reproduction details and validation commands.

The published code, skill instructions, and included examples use the [MIT license](LICENSE). Pillow has its own license. User references and third-party assets retain their own rights.
