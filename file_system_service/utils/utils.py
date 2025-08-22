from http import HTTPStatus
from http.client import HTTPException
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
        path.resolve(strict=True)
        if not path.is_relative_to(base_path):
            raise HTTPException(status_code=HTTPStatus.FORBIDDEN, detail="Invalid path being accessed.")
    except FileNotFoundError as err:
        # pathlibs is_file and is_dir do not work on non existent paths
        if "." in path.name:
            safe_check_path(path.parent, base_path)
        else:
            raise HTTPException(
                status_code=HTTPStatus.FORBIDDEN, detail="Invalid path being accessed and file not found."
            ) from err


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