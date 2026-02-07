"""Web demo for SlopScript."""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from slopscript.parser import parse
from slopscript.transformer import transform
from slopscript.emitter import emit
from slopscript.tokens import compare_tokens


app = FastAPI(title="SlopScript Demo")


class TranspileRequest(BaseModel):
    source: str


class TranspileResponse(BaseModel):
    python: str
    slop_tokens: int
    python_tokens: int
    savings: int
    savings_percent: float
    error: str | None = None


@app.post("/api/transpile", response_model=TranspileResponse)
def transpile_endpoint(req: TranspileRequest):
    try:
        tree = parse(req.source)
        ast = transform(tree)
        python_code = emit(ast)
        stats = compare_tokens(req.source, python_code)
        return TranspileResponse(
            python=python_code,
            slop_tokens=stats["slop_tokens"],
            python_tokens=stats["python_tokens"],
            savings=stats["savings"],
            savings_percent=stats["savings_percent"],
        )
    except Exception as e:
        return TranspileResponse(
            python="",
            slop_tokens=0,
            python_tokens=0,
            savings=0,
            savings_percent=0,
            error=str(e),
        )


@app.get("/")
def index():
    return FileResponse("static/index.html")


app.mount("/static", StaticFiles(directory="static"), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
