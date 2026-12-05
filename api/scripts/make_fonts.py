"""make_fonts: the variable Inter -> its Regular and Bold as static .ttf for the PDFs.

Run once: python scripts/make_fonts.py InterVariable.ttf (Inter 4.001, https://github.com/rsms/inter/releases).
fpdf2 can pin a variable font itself, but that took 2.5 s of CPU and ~50 MB on every PDF.
Nothing here runs in the app.
"""

import sys
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

FONTS = Path(__file__).resolve().parents[1] / 'fonts'
WEIGHTS = {'Regular': 400, 'Bold': 700}
OPTICAL_SIZE = 14                # the font's default, the one fpdf2 kept


def main() -> None:
    source = Path(sys.argv[1])
    for name, weight in WEIGHTS.items():
        font = instantiateVariableFont(TTFont(source), {'wght': weight, 'opsz': OPTICAL_SIZE}, updateFontNames=True)
        path = FONTS / f'Inter-{name}.ttf'
        font.save(path)
        print(f'{path.name}: {path.stat().st_size // 1024} KB')


if __name__ == '__main__':
    main()
