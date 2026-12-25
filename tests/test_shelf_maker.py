import itertools
import math

import ezdxf
import pytest

from shelf_maker import backbone_outline, divider_outline, main, total_height


def is_axis_aligned_closed(outline):
    pts = outline + outline[:1]
    return all(a[0] == b[0] or a[1] == b[1] for a, b in itertools.pairwise(pts))


def shoelace_area(outline):
    pts = outline + outline[:1]
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in itertools.pairwise(pts))) / 2


def test_divider_is_board_minus_two_slots():
    w, d, t = 300, 200, 6
    outline = divider_outline(w, d, t)
    assert is_axis_aligned_closed(outline)
    assert shoelace_area(outline) == pytest.approx(w * d - 2 * t * d / 2)


@pytest.mark.parametrize("number", [1, 2, 5])
def test_backbone_has_one_slot_per_board(number):
    d, h, t = 200, 120, 6
    outline = backbone_outline(d, h, t, number)
    assert is_axis_aligned_closed(outline)
    length = total_height(h, t, number)
    assert max(x for x, _ in outline) == pytest.approx(length)
    slots = number + 1
    assert shoelace_area(outline) == pytest.approx(length * d - slots * t * d / 2)


def test_slot_width_matches_material(tmp_path):
    d, h, t = 200, 120, 6
    outline = backbone_outline(d, h, t, 2)
    half_depth_runs = [
        b[0] - a[0] for a, b in itertools.pairwise(outline) if a[1] == b[1] == d / 2 and b[0] > a[0]
    ]
    assert all(math.isclose(run, t) for run in half_depth_runs)


def test_cli_writes_readable_dxf_and_svg(tmp_path):
    root = tmp_path / "box"
    written = main(["200", "300", "120", "6", "2", "-o", str(root), "--svg"])
    assert sorted(p.name for p in written) == [
        "box_backbone.dxf",
        "box_backbone.svg",
        "box_divider.dxf",
        "box_divider.svg",
    ]
    doc = ezdxf.readfile(tmp_path / "box_divider.dxf")
    (poly,) = doc.modelspace().query("LWPOLYLINE")
    assert poly.closed and len(poly) == 8
    assert "<path" in (tmp_path / "box_backbone.svg").read_text()


def test_rejects_impossible_dimensions():
    with pytest.raises(SystemExit):
        main(["200", "10", "120", "6", "2"])
