import os
import shutil
from pathlib import Path

from fastapi import APIRouter, HTTPException

from file_system_service.utils import safe_check_path

ROUTER = APIRouter(prefix="/folders", tags=["folders"])


@ROUTER.post("/create")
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


@ROUTER.get("/read")
def read_folder(path: str):
    root_directory = Path(os.environ.get("ROOT_DIRECTORY", "ROOT_DIRECTORY"))
    dir_path = root_directory / path
    safe_check_path(dir_path, root_directory)
    if not dir_path.exists() or not dir_path.is_dir():
        raise HTTPException(status_code=404, detail="Folder not found")
    try:
        contents = [
            {
                "name": item.name,
                "type": "Folder" if item.is_dir() else "File",
                "size": item.stat().st_size,
            }
            for item in dir_path.iterdir()
        ]
        return {"path": str(dir_path), "contents": contents}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@ROUTER.put("/update")
def rename_folder(original_path: str, new_folder_name: str):
    root_directory = Path(os.environ.get("ROOT_DIRECTORY", "ROOT_DIRECTORY"))
    old_path = (root_directory / original_path).resolve()
    new_path = (root_directory / new_folder_name).resolve()
    safe_check_path(new_path, root_directory)
    Path.rename(old_path, new_path)
    return new_path


@ROUTER.delete("/delete")
def delete_folder(path: str, recursive: bool = False):
    root_directory = Path(os.environ.get("ROOT_DIRECTORY", "ROOT_DIRECTORY"))
    dir_path = root_directory / path
    safe_check_path(dir_path, root_directory)
    if not dir_path.exists() or not dir_path.is_dir():
        raise HTTPException(status_code=404, detail="Folder not found")
    try:
        if recursive:
            shutil.rmtree(dir_path)
        else:
            dir_path.rmdir()
        return {"message": f"Folder deleted: {path}"}
    except OSError:
        raise HTTPException(
            status_code=400, detail="Folder not empty — use recursive=true"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
