"""Run with --export only after reviewing both PNG sizes."""
import argparse
from pathlib import Path

from pixel_art import Canvas, Sprite

PALETTE = {
    "K": "#181630", "S": "#9391b7", "W": "#fff4d7", "H": "#ffffff",
    "R": "#d62549", "B": "#92173f", "P": "#ff8d86",
    "D": "#343264", "V": "#57519e", "T": "#128999", "C": "#35ded2",
    "L": "#b8fff0", "O": "#ff673c", "Y": "#ffce55",
}


def ace():
    card = Canvas(16, 16, PALETTE)
    card.rect((1, 0, 14, 15), "K")
    for x in (1, 14):
        card.erase(x, 0)
        card.erase(x, 15)
    card.rect((2, 1, 13, 14), "S")
    card.rect((2, 1, 13, 13), "W")
    card.layer("ink")
    card.stamp(3, 1, [".R.", "R.R", "RRR", "R.R"])
    card.stamp(5, 6, [
        ".R..R.",
        "RPRRRR",
        "RRRRRB",
        ".RRRB.",
        "..BB..",
    ])
    card.stamp(10, 10, ["R.R", "RRR", "R.R", ".R."])
    sprite = Sprite("heart_ace", card, 7)
    sprite.capture()
    return sprite


def sentinel():
    body = Canvas(24, 24, PALETTE)
    body.stamp(0, 0, [
        "...........K",
        "..........KL",
        ".........KLL",
        "........KLCC",
        ".K.....KLCTD",
        ".KK...KLCTDK",
        ".KCK.KLCTDKV",
        ".KLKKCTDKKDD",
        "KLCKKTDKKKKK",
        "KCTKKDKKKKKK",
        "KCTKKKKKKKKK",
        "KTDK.KKKKKKK",
        "KVDKKDKKKKKK",
        "KDK.KVDKKKKK",
        "KK..KCTDKKKK",
        "K....KCTDKKK",
        "......KVDKKV",
        ".......KVDDC",
        "........KVDT",
        ".........KVD",
        "..........KC",
        "...........K",
    ])
    body.paste(12, 0, body.select((0, 0, 11, 23)))
    body.mirror((12, 0, 23, 23))
    sprite = Sprite("sentinel", body, 12)
    body.layer("eye")
    for rows, ms in [
        (["..OOOOOO..", ".OHYKKYYO.", "OYYYKKYYYO", ".OYYKKYYO.", "..OOOOOO.."], 1350),
        (["..........", ".OOOOOOOO.", "..YYKKYY..", "...OOOO...", ".........."], 70),
        (["..........", "..........", "..OOOOOO..", "..........", ".........."], 90),
        (["..........", "...OOOO...", "..YYKKYY..", ".OOOOOOOO.", ".........."], 70),
    ]:
        body.rect((7, 9, 16, 13), ".")
        body.stamp(7, 9, rows)
        sprite.capture(ms)
    return sprite


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--export", action="store_true")
    args = parser.parse_args()
    for asset in (ace(), sentinel()):
        print(asset.name, asset.build(args.output, scale=12, export=args.export))
