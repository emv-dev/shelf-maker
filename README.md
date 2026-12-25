# shelf-maker

[![CI](https://github.com/emv-dev/shelf-maker/actions/workflows/ci.yml/badge.svg)](https://github.com/emv-dev/shelf-maker/actions/workflows/ci.yml)

Generates laser-cutter files for a slot-together shelf or divider box from five numbers:
depth, width, shelf height, material thickness and number of shelves. Every joint is a
half-depth cross slot, so the parts press-fit together without screws or glue.

I wrote it at MIT to build racks sized to whatever electronics and plywood offcuts were on
hand, since remeasuring a CAD model for every new sheet thickness got old fast.

![Backbone and divider outlines](docs/parts.png)

<img src="imgs/IMG_1708.jpg" alt="A shelf cut with shelf-maker holding lab electronics" width="420"/>

## Use

```bash
pip install -r requirements.txt
python shelf_maker.py 200 300 120 6 3 -o rack --svg
```

```
Shelf 300 wide x 200 deep, 3 shelves of 120 in 6 material: 384 tall.
Cut 2 x backbone and 4 x divider.
Wrote rack_divider.dxf, rack_divider.svg, rack_backbone.dxf, rack_backbone.svg
```

Each file is a single closed outline in the units you used for the inputs. Run
`python shelf_maker.py -h` for the details.

## Tip: cut a gauge first

Sheet thickness varies more than the label says. Cut a comb of test slots in a scrap of the
same sheet and use the one that fits snugly as the thickness.

<img src="imgs/IMG_1749.jpg" alt="A slot-width gauge cut from plywood" width="300"/>

## Tests

```bash
pip install pytest
pytest -q   # outlines are closed, slot widths and areas match, DXF and SVG files load
```
