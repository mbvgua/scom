"""
main application entrypoint

NOTE:
    - Utilizing the logging module for basic logging in the app. setup
      getLogger() with the "__name__" parameter, which resolves to a modules
      absolute name, say app.routers.users, and this makes debugging
      significantly easier
"""

from contextlib import asynccontextmanager
import logging
import os

from fastapi import FastAPI, Request, status
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.exception_handlers import (
    http_exception_handler,
    request_validation_exception_handler,
)

from src.config import get_settings
from src.utils.jinja2 import format_markdown_to_html

settings = get_settings()

app: FastAPI = FastAPI(
    title="scom",
    description="main scom website",
    version="0.0.1",
    # openapi_url=None,  # enable this once the project goes live, to disable the api docs
)


# define styling and templates to use
templates: Jinja2Templates = Jinja2Templates(directory=settings.templates_dir)
templates.env.filters["markdown"] = (
    format_markdown_to_html  # custom jinja2 filter to format .md to .html
)
app.mount(
    "/static",
    StaticFiles(directory=settings.static_dir),
    name="static",
)

# import and register the routes
from src.routes import router as app_router
from src.api import router as api_router

app.include_router(app_router)
app.include_router(api_router)

# setup logging: https://realpython.com/python-logging/
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
formatter = logging.Formatter(
    "{levelname}:{asctime} - [{name}]:{message}",
    datefmt="%Y-%m-%d %H:%M",
    style="{",
)

console_handler = logging.StreamHandler()
console_handler.setLevel(logging.WARNING)
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)

if not settings.is_production:
    """
    Currently hosting on Vercel, and I cant write to files there. Hence if in a
    prod ennvironement, no logging for now. I can see the irony inthat, but
    it is what it is.
    """
    file_handler = logging.FileHandler(
        filename="app.log",
        mode="a",  # append, dont overwrite
        encoding="utf-8",
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    logger.addHandler(file_handler)

logger.info("app started...")


# error handling
@app.exception_handler(StarletteHTTPException)
async def general_http_exception_handler(
    request: Request, exception: StarletteHTTPException
):
    """
    handle exception errors asynchronously.
    this catches any StarletteHTTPException's raised via code execution.

    fastapi is built on top of starlette, hence why its execptions are also imported
    alongside those of fastapi, lest some will be missed.
    """
    print(f"Error: {exception}")

    # if url starts with "/api/..."
    if request.url.path.startswith("/api"):
        return await http_exception_handler(request, exception)

    message = (
        exception.detail
        if exception.detail
        else "An error occurred. Please check your request and try again?"
    )

    return templates.TemplateResponse(
        request,
        "errors/error.html",
        {
            "title": f"Error {exception.status_code}",
            "error_code": exception.status_code,
            "error_message": message,
        },
        status_code=exception.status_code,
    )


# Catch ANY unhandled exception (500 Internal Server Error)
@app.exception_handler(Exception)
async def custom_500_handler(request: Request, exception: Exception):
    """
    handle all the other server crashes not handled above.this is aimed at 5xx
    server codes, that mean an issue with the internal server. will most
    definetly not be present in a prod ennvironement(after deploying), but you
    never know ;)
    """
    print(f"Error: {exception}")

    return templates.TemplateResponse(
        request,
        "errors/error.html",
        {
            "title": "Error 500",
            "error_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
            "error_message": "Internal Server",
        },
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


# Validation Error Handling
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exception: RequestValidationError
):
    """
    handle validation errors asynchronously
    mostly via forms, or invalid data types while making requests
    """
    print(f"Error: {exception}")

    # if url starts with "/api/..." return JSON response
    if request.url.path.startswith("/api"):
        return await request_validation_exception_handler(request, exception)

    return templates.TemplateResponse(
        request,
        "errors/error.html",
        {
            "title": f"Error {status.HTTP_422_UNPROCESSABLE_CONTENT}",
            "error_code": status.HTTP_422_UNPROCESSABLE_CONTENT,
            "error_message": f"Error: {exception.errors()}",
        },
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
    )
