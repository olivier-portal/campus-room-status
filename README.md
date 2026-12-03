# Campus Room Status

A REST API that powers campus displays by showing which classrooms are available now and when occupied rooms will become free.

## Run locally

From the repository root, run these commands in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Open [Swagger UI](http://127.0.0.1:8000/docs) to explore the API, or send
`GET http://127.0.0.1:8000/api/v1/rooms?building=BAT-B` in Postman.

## Data and cache

The demo uses sample buildings, rooms, and events. Access to the school's
Google Workspace is required to validate the live integration.

The app loads data into memory at startup. It refreshes buildings and rooms
every hour and events every minute. If a refresh fails, the app continues
serving the last successfully loaded data.

## Run the tests

```powershell
.\.venv\Scripts\python.exe -m unittest -v test_cache
```

### Local configuration

The standard startup command uses the default cache refresh intervals: one
hour for buildings and rooms, and one minute for events.

To override these defaults, copy `.env.exemple` to `.env`, edit the values,
and add `--env-file .env` to the Uvicorn startup command:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --env-file .env