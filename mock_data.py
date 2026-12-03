ROOMS = [
    {
        "code": "A101",
        "name": "Salle A101",
        "building": {"id": "BAT-A", "name": "Bâtiment A"},
        "floor": "1",
        "capacity": 24,
        "type": "TP",
        "status": "available",
        "current_event": None,
        "next_event": None,
    },
    {
        "code": "A102",
        "name": "Salle A102",
        "building": {"id": "BAT-A", "name": "Bâtiment A"},
        "floor": "1",
        "capacity": 40,
        "type": "TP",
        "status": "available",
        "current_event": None,
        "next_event": None,
    },
    {
        "code": "B100",
        "name": "Salle B100",
        "building": {"id": "BAT-B", "name": "Bâtiment B"},
        "floor": "1",
        "capacity": 36,
        "type": "TD",
        "status": "available",
        "current_event": None,
        "next_event": None,
    },
]

EVENTS_BY_ROOM = {
    "B100": [
        {
            "title": "TD de Python",
            "start": "2026-12-02T14:51:00Z",
            "end": "2026-12-02T15:30:00Z",
            "organizer": "Équipe pédagogique",
        },
    ],
}

BUILDINGS = [
    {
        "id": "BAT-A",
        "name": "Bâtiment A",
        "address": "10 rue de l'Innovation",
        "floors": ["RDC", "1"],
    },
    {
        "id": "BAT-B",
        "name": "Bâtiment B",
        "address": "12 rue de l'Innovation",
        "floors": ["RDC", "1"],
    },
]
