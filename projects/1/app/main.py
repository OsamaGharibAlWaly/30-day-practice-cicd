from fastapi import FastAPI

app = FastAPI(title="Project 1 CI/CD Practice API")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/version")
def version() -> dict[str, str]:
    return {"project": "1", "api": "fastapi"}
