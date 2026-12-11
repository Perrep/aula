"""Structured Meebook weekplan data (fork addition, Perrep/aula).

Meebook already returns the weekplan as structured JSON, but the client only
keeps it as one HTML string per week (the "ugeplan" attribute). These helpers
keep the structure: one entry per task with the real date, subject and type,
used by the "Ugeplan data" sensor and the Ugeplan calendar.

Kept in its own module so the fork's changes to upstream files stay small.
"""

import datetime
import re

from homeassistant.components.calendar import CalendarEvent

DANISH_WEEKDAYS = ("mandag", "tirsdag", "onsdag", "torsdag", "fredag", "lørdag", "søndag")
NO_SUBJECT = "Ingen fag tilknyttet"


def meebook_day_date(label, week):
    """Return the date of a Meebook day label ("mandag 7. dec.") in an ISO week ("2026-W50").

    Meebook gives no year, so the weekday name is matched within the requested
    week. Returns None when the label or week can't be read.
    """
    if not label or not week:
        return None
    first = label.strip().split()[0].lower() if label.strip() else ""
    if first not in DANISH_WEEKDAYS:
        return None
    try:
        year, weeknum = week.split("-W")
        return datetime.date.fromisocalendar(
            int(year), int(weeknum), DANISH_WEEKDAYS.index(first) + 1
        )
    except (ValueError, TypeError):
        return None


def _text(value):
    """Return a cleaned text value (strings only, trimmed)."""
    if not isinstance(value, str):
        return ""
    return re.sub(r"\r\n?", "\n", value).strip()


def meebook_entries(person, week):
    """Return one dict per Meebook task in a person's weekplan for an ISO week.

    Keys: date (YYYY-MM-DD or None), day (Meebook's label), subject (None when
    Meebook says no subject), type (comment/task/assignment), title, text,
    author, group, id.
    """
    entries = []
    for day in (person or {}).get("weekPlan") or []:
        label = day.get("date")
        day_date = meebook_day_date(label, week)
        for task in day.get("tasks") or []:
            subject = _text(task.get("pill"))
            task_type = task.get("type")
            title = _text(task.get("title"))
            if task_type == "assignment":
                text = title
            else:
                text = _text(task.get("content")) or title
            entries.append(
                {
                    "date": day_date.isoformat() if day_date else None,
                    "day": label,
                    "subject": None if not subject or subject == NO_SUBJECT else subject,
                    "type": task_type,
                    "title": title or None,
                    "text": text,
                    "author": task.get("author") or None,
                    "group": task.get("group") or None,
                    "id": task.get("id"),
                }
            )
    return entries


def store_meebook_week(client, name, person, week, thisnext):
    """Save one child's structured week on the client and fill its Ugeplan calendar.

    Called right after the client builds the HTML "ugeplan" attribute, with the
    same arguments. "this" runs before "next", so "this" resets the calendar.
    Calendar events are only added for Meebook, which otherwise leaves the
    Ugeplan calendar empty.
    """
    entries = meebook_entries(person, week)
    client.ugep_data_week[thisnext] = week
    if thisnext == "this":
        client.ugep_data_attr[name] = entries
        client.ugep_events[name] = []
    else:
        client.ugepnext_data_attr[name] = entries
        client.ugep_events.setdefault(name, [])
    client.ugep_events[name].extend(meebook_calendar_events(entries))


def meebook_calendar_events(entries):
    """Return all-day calendar events for structured Meebook entries."""
    events = []
    for entry in entries:
        if not entry.get("date"):
            continue
        start = datetime.date.fromisoformat(entry["date"])
        summary = entry.get("subject") or entry.get("title") or "Ugeplan"
        events.append(
            CalendarEvent(
                summary=summary,
                start=start,
                end=start + datetime.timedelta(days=1),
                description=entry.get("text") or None,
            )
        )
    return events
