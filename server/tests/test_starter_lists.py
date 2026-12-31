"""6.2: the ready lists of a new network, in one file. 1b-02 and 1b-04 load them into tables."""

import json
from datetime import time
from pathlib import Path
from typing import Any

FILE = Path(__file__).resolve().parents[1] / "app" / "locales" / "starter_lists.json"
LISTS: dict[str, list[dict[str, Any]]] = json.loads(FILE.read_text(encoding="utf-8"))

# the columns of 6.2. the order in the file is display_order. a position has no color yet (1b-02)
FIELDS = {
    "positions": {"name", "is_lead", "counts_as_lead"},
    "absence_reasons": {"name", "requires_detail", "is_long_leave", "expects_document"},
    "document_types": {"name", "category", "has_expiry", "is_expected"},
    "shift_types": {"name", "requires_lead", "hours"},
}


def names(key: str, **having: object) -> list[str]:
    return [i["name"] for i in LISTS[key] if all(i[k] == v for k, v in having.items())]


def test_every_item_has_exactly_the_fields_of_its_table_and_its_own_name() -> None:
    assert set(LISTS) == set(FIELDS)
    for key, fields in FIELDS.items():
        assert all(set(item) == fields for item in LISTS[key]), key
        assert len(set(names(key))) == len(names(key)), key


def test_positions() -> None:
    assert names("positions") == ["אם", "משלימה", "פותחת", "מפעילה"]
    assert names("positions", is_lead=True) == ["אם"]
    assert names("positions", counts_as_lead=True) == ["אם", "משלימה"]


def test_absence_reasons() -> None:
    assert names("absence_reasons", is_long_leave=False) == ["מחלה", "חופשה", "אישי", "אחר"]
    # 5.11
    assert len(names("absence_reasons", is_long_leave=True)) == 3
    assert names("absence_reasons", requires_detail=True) == ["אחר"]
    assert names("absence_reasons", expects_document=True) == ["מחלה", "מחלה ממושכת"]


def test_document_types() -> None:
    assert names("document_types", category="staff_file") == [
        "צילום ת.ז",
        "טופס 101",
        "אישור ניהול חשבון",
        "תעודת הכשרה",
        "תעודת עזרה ראשונה",
        "אחר",
    ]
    assert names("document_types", category="absence") == ["אישור מחלה", "טופס אחר"]
    assert names("document_types", has_expiry=True) == ["טופס 101", "תעודת עזרה ראשונה"]
    assert names("document_types", is_expected=True) == [
        "צילום ת.ז",
        "טופס 101",
        "אישור ניהול חשבון",
    ]


def test_shift_types_and_their_hours() -> None:
    # 6.2: 0 is Sunday and 5 is Friday. no row for a day means the shift is off on that day
    week = {
        "פתיחה": {**dict.fromkeys(range(5), ("07:00", "07:30")), 5: ("07:00", "07:30")},
        "בוקר": {**dict.fromkeys(range(5), ("07:30", "12:30")), 5: ("07:30", "11:30")},
        "צהריים": dict.fromkeys(range(5), ("12:30", "16:00")),
    }
    found = {
        s["name"]: {h["weekday"]: (h["start_time"], h["end_time"]) for h in s["hours"]}
        for s in LISTS["shift_types"]
    }

    assert found == week
    assert names("shift_types", requires_lead=True) == ["בוקר", "צהריים"]
    for hours in found.values():
        for start, end in hours.values():
            assert time.fromisoformat(start) < time.fromisoformat(end)
