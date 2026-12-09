from pathlib import Path

BASE = (Path(__file__).parent / "files").resolve()

def read(name: str) -> str:
    # FIXED: resolve, then require the result to stay under BASE
    target = (BASE / name).resolve()
    if not target.is_relative_to(BASE):
        raise PermissionError("outside the files directory")
    return target.read_text()
