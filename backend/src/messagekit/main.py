from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.exc import TimeoutError as PoolTimeoutError
from starlette.exceptions import HTTPException

from .demo import router as demo_router
from .domain import TemplateError
from .routes import Session, router
from .schemas import ErrorResponse

app = FastAPI(title="MessageKit", version="1.0.0")
router.include_router(demo_router)
app.include_router(router)


def error_response(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse({"error": {"code": code, "message": message}}, status_code=status)


@app.exception_handler(TemplateError)
async def template_error(request: Request, error: TemplateError) -> JSONResponse:
    status = {"not_found": 404, "validation_error": 422}.get(error.code, 409)
    return error_response(status, error.code, str(error))


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, error: RequestValidationError) -> JSONResponse:
    issue = error.errors()[0]
    field = ".".join(map(str, issue["loc"][1:])) or "request"
    return error_response(422, "validation_error", f"{field}: {issue['msg']}")


@app.exception_handler(HTTPException)
async def http_error(request: Request, error: HTTPException) -> JSONResponse:
    code = "not_found" if error.status_code == 404 else "http_error"
    return error_response(error.status_code, code, error.detail)


@app.exception_handler(OperationalError)
@app.exception_handler(PoolTimeoutError)
async def unavailable(request: Request, error: Exception) -> JSONResponse:
    return error_response(503, "unavailable", "Database temporarily unavailable.")


@app.exception_handler(Exception)
async def internal_error(request: Request, error: Exception) -> JSONResponse:
    return error_response(500, "internal_error", "Unexpected server error.")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/ready", responses={503: {"model": ErrorResponse}})
async def ready(session: Session) -> dict[str, str]:
    await session.execute(text("SELECT 1"))
    return {"status": "ready"}
