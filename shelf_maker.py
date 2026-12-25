#!/usr/bin/env python3
"""shelf_maker: laser-cuttable shelves and divider boxes from five numbers.

Written by Enrique Mendez in 2019 (originally the ``shelfMaker`` script).

A shelf is two "backbone" side pieces with N+1 slots, plus N+1 identical
"divider" boards that slide into those slots. Every part interlocks with
half-depth slots, so the shelf assembles without screws. See docs/diagram.txt for the
original ASCII-art diagram of the parts.

Run ``python shelf_maker.py -h`` for the parameters. Output is one DXF (and
optionally SVG) file per part, each a single closed outline in the same units
you give the dimensions in.
"""

from __future__ import annotations

import argparse
from pathlib import Path

Point = tuple[float, float]


def divider_outline(width: float, depth: float, thickness: float) -> list[Point]:
    """Closed outline of one shelf board, with a half-depth slot at each end."""
    w, d, t = width, depth, thickness
    return [
        (0, 0),
        (w, 0),
        (w, d / 2),
        (w - t, d / 2),
        (w - t, d),
        (t, d),
        (t, d / 2),
        (0, d / 2),
    ]


def total_height(height: float, thickness: float, number: int) -> float:
    """Outside height of the finished shelf."""
    return thickness * (number + 1) + number * height


def backbone_outline(depth: float, height: float, thickness: float, number: int) -> list[Point]:
    """Closed outline of one side piece with ``number + 1`` slots for the boards."""
    d, h, t = depth, height, thickness
    step = t + h
    points: list[Point] = [(0, 0), (0, d / 2)]
    for i in range(number):
        x = i * step
        points += [(x + t, d / 2), (x + t, d), (x + t + h, d), (x + t + h, d / 2)]
    end = number * step + t
    points += [(end, d / 2), (end, 0)]
    return points


def write_dxf(path: Path, outline: list[Point]) -> None:
    import ezdxf

    doc = ezdxf.new()
    doc.modelspace().add_lwpolyline(outline, close=True)
    doc.saveas(path)


def write_svg(path: Path, outline: list[Point], units: str = "mm") -> None:
    """Plain SVG with one hairline path, the usual input for laser cutter software."""
    xs = [x for x, _ in outline]
    ys = [y for _, y in outline]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    # SVG y points down; flip so the drawing matches the DXF.
    d = " ".join(f"{'M' if i == 0 else 'L'}{x - min(xs):g},{max(ys) - y:g}" for i, (x, y) in enumerate(outline))
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}{units}" height="{h:g}{units}" '
        f'viewBox="0 0 {w:g} {h:g}">\n'
        f'  <path d="{d} Z" fill="none" stroke="red" stroke-width="0.1"/>\n'
        "</svg>\n"
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("depth", type=float, help="depth of the shelf, front to back")
    parser.add_argument("width", type=float, help="outside width of the shelf")
    parser.add_argument("height", type=float, help="clear height of one shelf, top of one board to the next")
    parser.add_argument("thickness", type=float, help="thickness of the sheet material")
    parser.add_argument("number", type=int, help="number of shelves")
    parser.add_argument("-o", "--outfile", default="shelf", help='root of the output file names (default "shelf")')
    parser.add_argument("--svg", action="store_true", help="also write SVG files")
    parser.add_argument("--units", default="mm", help="units for the SVG size attributes (default mm)")
    return parser


def main(argv: list[str] | None = None) -> list[Path]:
    args = build_parser().parse_args(argv)
    if min(args.depth, args.width, args.height, args.thickness) <= 0 or args.number < 1:
        raise SystemExit("All dimensions must be positive and there must be at least one shelf.")
    if args.width <= 2 * args.thickness:
        raise SystemExit("The width must be more than twice the material thickness.")

    parts = {
        "divider": divider_outline(args.width, args.depth, args.thickness),
        "backbone": backbone_outline(args.depth, args.height, args.thickness, args.number),
    }
    print(
        f"Shelf {args.width:g} wide x {args.depth:g} deep, {args.number} shelves of {args.height:g} "
        f"in {args.thickness:g} material: {total_height(args.height, args.thickness, args.number):g} tall."
    )
    print(f"Cut 2 x backbone and {args.number + 1} x divider.")

    written = []
    for name, outline in parts.items():
        dxf = Path(f"{args.outfile}_{name}.dxf")
        write_dxf(dxf, outline)
        written.append(dxf)
        if args.svg:
            svg = dxf.with_suffix(".svg")
            write_svg(svg, outline, args.units)
            written.append(svg)
    print("Wrote " + ", ".join(str(p) for p in written))
    return written


if __name__ == "__main__":
    main()
