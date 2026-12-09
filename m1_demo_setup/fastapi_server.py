# FastAPI server: exposes functions as HTTP endpoints, for programs written by developers.
from fastapi import FastAPI
import uvicorn

app = FastAPI(title="Calculator API")


@app.get("/add")                          # 1. decorator turns a function into an endpoint
def add(a: float, b: float) -> float:
    """Add two numbers."""
    return a + b


@app.get("/multiply")
def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b


if __name__ == "__main__":
    # 2. serve it over HTTP: http://127.0.0.1:8000  (docs: http://127.0.0.1:8000/docs)
    uvicorn.run(app, host="127.0.0.1", port=8000)
