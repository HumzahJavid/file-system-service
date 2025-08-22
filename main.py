"""
Module containing the REST endpoints
"""

from __future__ import annotations

import os
from pathlib import Path
import shutil
from fastapi import APIRouter, FastAPI, HTTPException
from file_system_service.utils.utils import safe_check_path, read_dir
import uvicorn

app = FastAPI()
ROUTER = APIRouter()

@app.get("/")
async def root():
    return {"message": "Hello World"}


@ROUTER.post("/root/create")
def create_folder(folder_name: str):
    root_directory = Path(os.environ.get("ROOT_DIRECTORY", "ROOT_DIRECTORY"))
    path = root_directory / folder_name
    safe_check_path(path, root_directory)
    try:
        path.mkdir(parents=True, exist_ok=False)
        return {"message": f"Folder created at {path}"}
    except FileExistsError:
        raise HTTPException(status_code=400, detail="Folder already exists")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# TODO
@ROUTER.get("/folders/read")
def read_folder(path: str):
    root_directory = Path(os.environ.get("ROOT_DIRECTORY", "ROOT_DIRECTORY"))
    dir_path = root_directory / path
    # resolved_path = root_directory/dir_path
    print("unresolved full path", dir_path)
    safe_check_path(dir_path, root_directory)
    if not dir_path.exists() or not dir_path.is_dir():
        raise HTTPException(status_code=404, detail="Folder not found")
    try:
        # file_type = dir_path.is_dir() ? "folder": "file"
        contents = [{"name":item.name, "type": item.is_dir() ,"size":item.stat().st_size} for item in dir_path.iterdir()]
        return {"path": str(dir_path), "contents": contents}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@ROUTER.put("/folders/update") 
def rename_folder(original_path: str, new_folder_name: str):
    root_directory = Path(os.environ.get("ROOT_DIRECTORY", "ROOT_DIRECTORY"))
    old_path = (root_directory / original_path).resolve()
    new_path = (root_directory / new_folder_name).resolve()
    print("LOG: new path will be ", new_path)
    safe_check_path(new_path, root_directory)
    Path.rename(old_path, new_path)
    return new_path


@ROUTER.delete("/folders/delete")
def delete_folder(path: str, recursive: bool = False):
    root_directory = Path(os.environ.get("ROOT_DIRECTORY", "ROOT_DIRECTORY"))
    dir_path = root_directory/path
    safe_check_path(dir_path, root_directory)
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