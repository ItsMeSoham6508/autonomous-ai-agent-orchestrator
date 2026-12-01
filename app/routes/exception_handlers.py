from http import HTTPStatus
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.util.standard_response import StandardResponse


def setup_exception_handlers(app: FastAPI) -> FastAPI:
    @app.exception_handler(Exception)
    async def exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            content=StandardResponse(
                data=None,
                message=str(exc),
                status=HTTPStatus.INTERNAL_SERVER_ERROR
            ).model_dump(mode="json"),
            status_code=HTTPStatus.INTERNAL_SERVER_ERROR
        )

    return app