"""Build the Windows TrueType font from the game's 5x7 pixel shapes."""
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

ROOT = Path(__file__).resolve().parents[1]
FAMILY = "Aardvark Mono"
COPYRIGHT = "Copyright (c) 2026 Aardvarkland contributors. All rights reserved."
CELL = 128
ADVANCE = 6 * CELL


def game_atlas():
    with TemporaryDirectory() as directory:
        path = Path(directory)
        (path / "aardvark_mono.rs").write_bytes(
            (ROOT / "src/aardvark_mono.rs").read_bytes()
        )
        (path / "export.rs").write_text(
            "mod aardvark_mono;\n"
            "use std::io::Write;\n"
            "fn main() { std::io::stdout().write_all(&aardvark_mono::atlas()).unwrap(); }\n",
            encoding="ascii",
        )
        exe = path / "export.exe"
        subprocess.run(
            [os.environ.get("RUSTC", "rustc"), str(path / "export.rs"), "-o", str(exe)],
            check=True,
        )
        return subprocess.check_output([str(exe)])


def outline(pixels):
    # Cancel shared edges so connected pixels form clean contours.
    edges = {}
    for x, y in sorted(pixels):
        corners = [(x, y), (x, y + 1), (x + 1, y + 1), (x + 1, y)]
        for a, b in zip(corners, corners[1:] + corners[:1]):
            if a in edges.get(b, ()):
                edges[b].remove(a)
                if not edges[b]:
                    del edges[b]
            else:
                edges.setdefault(a, set()).add(b)

    pen = TTGlyphPen(None)
    while edges:
        start = min(edges)
        point = start
        previous = None
        pen.moveTo(tuple(value * CELL for value in point))
        while True:
            choices = edges[point]
            if previous is None or len(choices) == 1:
                target = min(choices)
            else:
                dx, dy = point[0] - previous[0], point[1] - previous[1]
                target = min(
                    choices,
                    key=lambda to: dx * (to[1] - point[1]) - dy * (to[0] - point[0]),
                )
            choices.remove(target)
            if not choices:
                del edges[point]
            if target == start:
                pen.closePath()
                break
            pen.lineTo(tuple(value * CELL for value in target))
            previous, point = point, target
    return pen.glyph()


def main():
    atlas = game_atlas()
    if len(atlas) != 95 * 48:
        raise ValueError("Unexpected game font atlas dimensions")

    glyphs = {".notdef": outline({(x, y) for x in range(5) for y in range(7)
                                 if x in (0, 4) or y in (0, 6)})}
    cmap = {}
    for code in range(32, 127):
        name = "space" if code == 32 else f"uni{code:04X}"
        start = (code - 32) * 48
        pixels = {(x, 6 - y) for y in range(8) for x in range(5)
                  if atlas[start + y * 6 + x]}
        glyphs[name] = outline(pixels)
        cmap[code] = name

    font = FontBuilder(1024, isTTF=True)
    font.updateHead(created=3868387200, modified=3868387200)
    font.font.recalcTimestamp = False
    font.setupGlyphOrder(list(glyphs))
    font.setupCharacterMap(cmap)
    font.setupGlyf(glyphs)
    for glyph in glyphs.values():
        glyph.recalcBounds(font.font["glyf"])
    font.setupHorizontalMetrics({name: (ADVANCE, getattr(glyph, "xMin", 0))
                                 for name, glyph in glyphs.items()})
    font.setupHorizontalHeader(ascent=896, descent=-128)
    font.setupNameTable({
        "copyright": COPYRIGHT,
        "familyName": FAMILY,
        "styleName": "Regular",
        "uniqueFontIdentifier": "Aardvarkland:AardvarkMono-Regular:1.1",
        "fullName": FAMILY,
        "psName": "AardvarkMono-Regular",
        "version": "Version 1.100",
        "licenseDescription": "Licensed for personal use under the Aardvark Mono license.",
        "licenseInfoURL": "https://github.com/MaxmilianBaron/Aardvark-Mono/blob/main/LICENSE.txt",
    })
    font.setupOS2(version=4, sTypoAscender=896, sTypoDescender=-128,
                  usWinAscent=896, usWinDescent=128, sCapHeight=896,
                  sxHeight=640, fsType=2, fsSelection=0xC0)
    font.setupPost(isFixedPitch=1)
    font.save(ROOT / "fonts/AardvarkMono-Regular.ttf")


if __name__ == "__main__":
    main()
