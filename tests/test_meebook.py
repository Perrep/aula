import datetime

from custom_components.aula.meebook import (
    meebook_calendar_events,
    meebook_day_date,
    meebook_entries,
    store_meebook_week,
)

PERSON = {
    "id": 1,
    "name": "Andrea Testesen",
    "weekPlan": [
        {
            "date": "mandag 7. dec.",
            "tasks": [
                {
                    "id": 10,
                    "type": "task",
                    "author": "Lærer",
                    "group": "1.B",
                    "pill": "Dansk",
                    "content": "Læs s. 124-125 til tirsdag.",
                },
                {
                    "id": 11,
                    "type": "comment",
                    "pill": "Ingen fag tilknyttet",
                    "content": "Husk madpakke\r\n",
                },
            ],
        },
        {"date": "tirsdag 8. dec.", "tasks": []},
        {
            "date": "onsdag 9. dec.",
            "tasks": [{"id": 12, "type": "assignment", "pill": "Matematik", "title": "Opgave 3"}],
        },
    ],
}


def test_day_date_uses_iso_week():
    assert meebook_day_date("mandag 7. dec.", "2026-W50") == datetime.date(2026, 12, 7)
    assert meebook_day_date("Fredag 2. jan.", "2026-W53") == datetime.date(2027, 1, 1)
    assert meebook_day_date("noget andet", "2026-W50") is None
    assert meebook_day_date(None, "2026-W50") is None


def test_entries_keep_structure():
    entries = meebook_entries(PERSON, "2026-W50")
    assert len(entries) == 3
    first = entries[0]
    assert first["date"] == "2026-12-07"
    assert first["subject"] == "Dansk"
    assert first["type"] == "task"
    assert first["text"] == "Læs s. 124-125 til tirsdag."
    assert first["author"] == "Lærer"
    assert entries[1]["subject"] is None
    assert entries[1]["text"] == "Husk madpakke"
    assert entries[2]["date"] == "2026-12-09"
    assert entries[2]["text"] == "Opgave 3"


def test_calendar_events_are_all_day():
    events = meebook_calendar_events(meebook_entries(PERSON, "2026-W50"))
    assert [e.summary for e in events] == ["Dansk", "Ugeplan", "Matematik"]
    assert events[0].start == datetime.date(2026, 12, 7)
    assert events[0].end == datetime.date(2026, 12, 8)


def test_store_this_then_next():
    class FakeClient:
        ugep_data_attr = {}
        ugepnext_data_attr = {}
        ugep_data_week = {}
        ugep_events = {"Andrea": ["stale"]}

    client = FakeClient()
    store_meebook_week(client, "Andrea", PERSON, "2026-W50", "this")
    store_meebook_week(client, "Andrea", PERSON, "2026-W51", "next")
    assert len(client.ugep_data_attr["Andrea"]) == 3
    assert client.ugepnext_data_attr["Andrea"][0]["date"] == "2026-12-14"
    assert client.ugep_data_week == {"this": "2026-W50", "next": "2026-W51"}
    assert len(client.ugep_events["Andrea"]) == 6
