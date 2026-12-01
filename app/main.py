from http import HTTPStatus
from fastapi import FastAPI, HTTPException, status, Request
from fastapi.responses import JSONResponse
from ollama import ChatResponse
from pydantic import Json
from app.ai.config_parser import config_parser, config_save
from app.ai.ollama_client import OllamaClient
from app.ai_tools.search_engine import Search
from app.dto.application_response_dto import ApplicationResponseDto
from app.dto.register_application_dto import RegisterApplicationDto
from app.dto.update_application_dto import UpdateApplicationDto
from app.routes.application_registry_endpoints import setup_application_registry_endpoints
from app.routes.exception_handlers import setup_exception_handlers
from app.service.application_service import DatabaseService
from app.routes.upload_endpoints import setup_upload_endpoints
from app.util.standard_response import StandardResponse

app = FastAPI()

app = setup_upload_endpoints(app)
app = setup_exception_handlers(app)
app = setup_application_registry_endpoints(app)


@app.get("/", response_model=StandardResponse[dict[str, str]])
async def root():
    return StandardResponse(
        data={"message": "API is running"},
        message="Success",
        status=HTTPStatus.OK,
    )

@app.get(
    "/ai",
    response_model=StandardResponse[str]
)
async def get_response(file_path: str, prompt: str):
    print(file_path)
    config = config_parser(file_path=file_path)
    if (config["provider"] == "ollama"):
        ai = OllamaClient(config["role"], config["instructions"], config["history"], config["model"])
        response = await ai.generate_response(
            {
                "prompt": prompt
            }
        )   

        config_save(file_path=file_path, message=prompt, role='user')
        config_save(file_path=file_path, message=response, role='assistant')

        return StandardResponse(
            data=response,
            message="Successfully queried ai",
            status=HTTPStatus.OK
        )


@app.get(
    "/search",
    response_model=StandardResponse
)
async def search(q: str):
    s = Search()
    result = await s.search_json_format(q)

    return StandardResponse(
        data=result,
        message="Successfully queried searxng",
        status=HTTPStatus.OK
    )

    
