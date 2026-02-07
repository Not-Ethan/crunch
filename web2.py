"""Web demo for SlopScript v2 - Stack-based token-optimized language."""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel
import tiktoken

from slopscript2.vm import SSv2, execute as ssv2_execute
from slopscript2.transpiler import to_python_demo


app = FastAPI(title="SlopScript v2 Demo")

# Token encoder
enc = tiktoken.get_encoding("cl100k_base")


class ExecuteRequest(BaseModel):
    code: str


class ExecuteResponse(BaseModel):
    result: str | None
    output: list[str]
    python: str
    ssv2_tokens: int
    python_tokens: int
    savings: int
    savings_percent: float
    error: str | None = None


@app.post("/api/execute", response_model=ExecuteResponse)
def execute_endpoint(req: ExecuteRequest):
    try:
        # Execute SSv2 code
        vm = SSv2()
        result = vm.run(req.code)
        output = vm.output

        # Generate Python equivalent
        python_code = to_python_demo(req.code)

        # Token counts
        ssv2_tokens = len(enc.encode(req.code))
        python_tokens = len(enc.encode(python_code))
        savings = python_tokens - ssv2_tokens
        savings_pct = (savings / python_tokens * 100) if python_tokens > 0 else 0

        return ExecuteResponse(
            result=str(result) if result is not None else None,
            output=output,
            python=python_code,
            ssv2_tokens=ssv2_tokens,
            python_tokens=python_tokens,
            savings=savings,
            savings_percent=round(savings_pct, 1),
        )
    except Exception as e:
        return ExecuteResponse(
            result=None,
            output=[],
            python="",
            ssv2_tokens=0,
            python_tokens=0,
            savings=0,
            savings_percent=0,
            error=str(e),
        )


@app.get("/")
def index():
    return FileResponse("static/v2.html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
