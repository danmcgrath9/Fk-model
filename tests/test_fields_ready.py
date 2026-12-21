"""When a day's fields are final: a drawn field, and what changed between two looks."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "research", "greyhound"))
import topaz_fields_ready as F   # noqa: E402


def run(dog, box=None, out=False, price=3.0):
    return {"dogId": dog, "boxNumber": box, "scratched": out, "startPrice": price}


def test_a_field_counts_boxes_reserves_scratchings_and_grv_prices():
    f = F.field([run(1, 1), run(2, 2), run(3), run(4, 4, out=True)])
    assert f == {"box": {"1": "1", "2": "2"}, "reserves": 1, "out": ["4"], "priced": True}
    assert not F.field([run(1, 1), run(2, 2, price=None)])["priced"] and not F.field([])["priced"]


def test_a_scratching_is_not_a_changed_field_but_a_new_dog_is():
    was = {"1": F.field([run(1, 1), run(2, 2), run(9)])}
    assert F.changed(was, was) == (0, 0)
    assert F.changed(was, {"1": F.field([run(1, 1), run(2, 2, out=True), run(9)])}) == (0, 1)
    assert F.changed(was, {"1": F.field([run(1, 1), run(2, 2, out=True), run(9, 2)])}) == (0, 1)   # the reserve got its box
    assert F.changed(was, {"1": F.field([run(1, 1), run(7, 2), run(9)])}) == (1, 0)                # another dog in box 2
    assert F.changed(was, {"1": F.field([run(1, 1), run(2, 2), run(7, 3)])}) == (1, 0)             # a dog added
