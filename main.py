"""
Module containing the REST endpoints
"""

from __future__ import annotations

import os
from pathlib import Path
import shutil
from fastapi import APIRouter, FastAPI, HTTPException
from file_system_service.utils import safe_check_path
from file_system_service.file_system_service import ROUTER
import uvicorn

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}

app.include_router(ROUTER)

if __name__ == "__main__":
    uvicorn.run("main:app", port=8001, reload=True, access_log=False)