import tarfile
import zipfile
from pathlib import Path


def extract(archive: str, dest: str) -> None:
    base = Path(dest).resolve()
    with zipfile.ZipFile(archive) as zf:
        for member in zf.infolist():
            target = (base / member.filename).resolve()
            # FIXED: every member must land inside dest
            if not target.is_relative_to(base):
                raise ValueError(f"archive member escapes the destination: {member.filename}")
            if member.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(zf.read(member))


def extract_tar(archive: str, dest: str) -> None:
    with tarfile.open(archive) as tf:
        # FIXED: the "data" filter refuses members outside dest, links that
        # point out of it, device files and setuid bits
        tf.extractall(dest, filter="data")
