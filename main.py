"""
Module containing the REST endpoints
"""

from __future__ import annotations

from http.client import HTTPException
import os
from pathlib import Path
import shutil
from fastapi import APIRouter, FastAPI
from file_system_service.utils.utils import safe_check_path, read_dir
import uvicorn

app = FastAPI()
ROUTER = APIRouter()

@app.get("/")
async def root():
    return {"message": "Hello World"}


@ROUTER.post("/root/create")
def create_folder(folder_name: str):
    path = Path(folder_name)
    try:
        path.mkdir(parents=True, exist_ok=False)
        return {"message": f"Folder created at {path}"}
    except FileExistsError:
        raise HTTPException(status_code=400, detail="Folder already exists")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@ROUTER.get("/folders/read")
def read_folder(path: str):
    dir_path = Path(path)
    if not dir_path.exists() or not dir_path.is_dir():
        raise HTTPException(status_code=404, detail="Folder not found")
    try:
        contents = [item.name for item in dir_path.iterdir()]
        return {"path": str(dir_path), "contents": contents}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# @ROUTER.put("/folders/update") # is this meant to be the same as renaming?


@ROUTER.delete("/folders/delete")
def delete_folder(path: str, recursive: bool = False):
    dir_path = Path(path)
    if not dir_path.exists() or not dir_path.is_dir():
        raise HTTPException(status_code=404, detail="Folder not found")
    try:
        if recursive:
            shutil.rmtree(dir_path)
        else:
            dir_path.rmdir()
        return {"message": f"Folder deleted: {path}"}
    except OSError as e:
        raise HTTPException(status_code=400, detail="Folder not empty — use recursive=true")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


app.include_router(ROUTER)

if __name__ == "__main__":

    uvicorn.run("main:app", port=8001, reload=True, access_log=False)