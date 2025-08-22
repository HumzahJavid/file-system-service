from http import HTTPStatus
from fastapi import HTTPException
from pathlib import Path
import os


def safe_check_path(path: Path, base_path: Path) -> None:
    """
    Check to ensure the path does contain the base path and that it does not resolve to some other directory
    :param path: the path (folder) to check
    :param base_path: base path to check against
    :return:
    """
    try:
        resolved_path = path.resolve(strict=False)
        resolved_base_path = base_path.resolve(strict=False)
        print(f"resolved path is {resolved_path}")
        print(f"resolved BASE path is {resolved_base_path}")
        print("is path relative to base ", resolved_path.is_relative_to(resolved_base_path))
        if not resolved_path.is_relative_to(resolved_base_path):
            raise HTTPException(status_code=HTTPStatus.FORBIDDEN, detail="Invalid path being accessed.")
       
        if path.is_file() or "." in path.name: # do we want to remove file "."?            
             raise HTTPException(
                  status_code=HTTPStatus.FORBIDDEN, detail="This route does not accept Files."
                  )      
        
    except Exception as arr:
        print("Unknown exception encountered of type ", type (arr))
        raise arr


def read_dir(path: Path) -> list[str]:
    """
    Lists the folder contents
    :param path: The path to the directory to get the contents of
    :return: A list of paths in the given param path
    """
    try:
        return os.listdir(path)
    except Exception as err:
        raise HTTPException(
            status_code=HTTPStatus.INTERNAL_SERVER_ERROR,
            detail=f"There was an error returning the files {err}, {type(err)}",
        ) from err