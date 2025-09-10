import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles


def mount_frontend(app: FastAPI) -> None:
    root_dir = os.path.dirname(os.path.dirname(__file__))
    frontend_dir = os.path.join(root_dir, "frontend")
    if os.path.isdir(frontend_dir):
        app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")



