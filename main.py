from fastapi import FastAPI

app = FastAPI(title="Campus Room Status")


@app.get("/api/v1/health")
def health() -> dict[str, str]:
    return {"status": "starting", "version": "0.1.0"}
