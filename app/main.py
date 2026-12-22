import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.auth.router import router as auth
from app.catalog.router import router as catalog
from app.core.errors import ApiError
from app.inventory.router import router as stock
from app.orders.router import router as orders

app = FastAPI(title="Food Distribution API")
for router in (auth, catalog, stock, orders):
    app.include_router(router, prefix="/api/v1")


@app.middleware("http")
async def request_id(request: Request, call_next):
    request.state.request_id = str(uuid.uuid4())
    response = await call_next(request)
    response.headers["X-Request-ID"] = request.state.request_id
    return response


def error(request, status, code, message, details=()):
    body = {"code": code, "message": message, "details": list(details), "request_id": request.state.request_id}
    return JSONResponse({"error": body}, status_code=status)


@app.exception_handler(ApiError)
def api_error(request: Request, e: ApiError):
    return error(request, e.status, e.code, e.message, e.details)


@app.exception_handler(IntegrityError)
def duplicate(request: Request, e: IntegrityError):
    return error(request, 409, "DUPLICATE", "This record already exists.")


@app.get("/api/v1/health")
def health():
    return {"status": "ok"}