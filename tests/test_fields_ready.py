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


def test_one_track_under_its_names():
    assert F.same_track("The Meadows", "Meadows (MEP)") and F.same_track("THE MEADOWS", "The Meadows")
    assert not F.same_track("Sandown Park", "The Meadows") and not F.same_track("", "")


def waited(looks, tabs, minutes=60):
    """Every look 5 minutes apart on a clock of our own. (how it ended, looks made, seconds waited)."""
    t, said, made = [0.0], [], []

    def step(seq):
        def once():
            v = seq[min(len(made) - (seq is tabs), len(seq) - 1)]
            if seq is looks:
                made.append(1)
            if isinstance(v, Exception):
                raise v
            return v
        return once
    end = F.wait(step(looks), step(tabs), minutes, 5, say=lambda *a, **k: said.append(a[0]), clock=lambda: t[0],
                 sleep=lambda s: t.__setitem__(0, t[0] + s))
    return end, len(made), t[0], said


def test_waiting_ends_when_grv_prices_every_race_or_tab_opens_them_all():
    f = F.field([run(i, i) for i in range(1, 6)])
    no = F.field([run(i, i, price=None) for i in range(1, 6)])
    end, looks, secs, said = waited([{"1": no, "2": no}, {"1": f, "2": no}, {"1": f, "2": f}], [(0, 0), (0, 2)])
    assert (end, looks, secs) == ("ready", 3, 600) and "tipped 1 of 2" in said[1] and "opened 0 of 2" in said[1]
    assert waited([{"1": no, "2": no}], [(0, 2), (1, 2), (2, 2)])[:2] == ("tab", 3)       # one race open is not all
    assert waited([{"1": no}], [(0, 0)], minutes=20)[:3] == ("time", 5, 1200)             # looks at 0, 5, 10, 15 and 20
    assert waited([{}], [(0, 0)], minutes=10)[0] == "time"                                # no races listed is not ready


def test_one_failed_look_does_not_end_the_wait():
    f = F.field([run(i, i) for i in range(1, 6)])
    end, looks, _, said = waited([ValueError("x"), {"1": f}], [ValueError("y"), (0, 1)])
    assert (end, looks) == ("ready", 2) and "GRV could not be read" in said[0] and "TAB could not be read" in said[1]


def test_what_grv_has_published_counts_dogs_in_a_box_only():
    races = [{"raceId": 1, "tip1": 4, "analystComment": "x"}, {"raceId": 2, "tip1": None}]
    runs = {1: [{**run(1, 1), "rating": 80}, {**run(2, 2, price=None), "rating": None}, {**run(3), "rating": 70}],
            2: [run(4, 1, out=True), run(5, 5)]}
    t = F.said(races, runs)
    assert (t["races"], t["dogs"], t["startPrice"], t["rating"], t["tip1"], t["analystComment"]) == (2, 3, 2, 1, 1, 1)


def test_priced_without_tips_is_not_ready():
    f = F.field([run(i, i) for i in range(1, 6)])
    end, looks, _, _ = waited([{"1": {**f, "tips": False}}, {"1": {**f, "tips": True}}], [(0, 0)])
    assert (end, looks) == ("ready", 2)


def test_race_types_the_model_reads_cannot_read_or_finds_empty():
    races = [{"raceId": i} for i in (1, 2, 3, 4)]
    runs = {1: [{"raceType": "Grade 5"}], 2: [{"raceType": "Special Event"}], 3: [{"raceType": None}], 4: [{}, {"raceType": "Maiden Heat"}]}
    assert F.class_read(races, runs) == (2, 1, 1, ["Special Event"])
    assert F.class_read([], {}) == (0, 0, 0, [])
