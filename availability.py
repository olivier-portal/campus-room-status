from datetime import date, datetime, timedelta


def room_availability(events: list[dict], now: datetime):
    current_event = None
    next_event = None

    events = sorted(events, key=lambda event: event["start"])

    for event in events:
        start = datetime.fromisoformat(event["start"])
        end = datetime.fromisoformat(event["end"])

        if start <= now < end and current_event is None:
            current_event = event
        elif now < start:
            next_event = event
            break
    if current_event is not None:
        status = "occupied"
    elif next_event is not None and (
        datetime.fromisoformat(next_event["start"]) - now < timedelta(minutes=30)
    ):
        status = "upcoming"
    else:
        status = "available"

    return {
        "status": status,
        "current_event": current_event,
        "next_event": next_event,
    }


def events_for_period(events: list[dict], start: date, end: date):
    matching_events = []

    for event in events:
        event_date = datetime.fromisoformat(event["start"]).date()

        if start <= event_date <= end:
            matching_events.append(event)

    return matching_events
