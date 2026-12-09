from pathlib import Path

BASE = Path(__file__).parent / "files"

def read(name: str) -> str:
    # VULNERABLE: "../" walks out of BASE
    return (BASE / name).read_text()
