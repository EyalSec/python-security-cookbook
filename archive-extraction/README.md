# Zip slip: safe archive extraction in Python

**How do I extract a zip or tar archive safely in Python?** Check every member's final path before writing it. A member named `../../etc/cron.d/job`, an absolute path or a symlink pointing out of the destination makes a naive extraction loop write wherever the archive says ("zip slip"). Resolve the joined path and require it to stay inside the destination; for tar files use the `data` extraction filter.

This is the archive form of **How do I find path traversal in Python code?**: look for `os.path.join(dest, member.filename)` followed by `open(..., "wb")`, and for `tarfile.extractall()` without `filter=`.

## Vulnerable

```python
def extract(archive: str, dest: str) -> None:
    with zipfile.ZipFile(archive) as zf:
        for member in zf.infolist():
            # VULNERABLE: "../" in a member name writes outside dest
            target = os.path.join(dest, member.filename)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "wb") as out:
                out.write(zf.read(member))
```

## Fixed

```python
def extract(archive: str, dest: str) -> None:
    base = Path(dest).resolve()
    with zipfile.ZipFile(archive) as zf:
        for member in zf.infolist():
            target = (base / member.filename).resolve()
            # FIXED: every member must land inside dest
            if not target.is_relative_to(base):
                raise ValueError(f"archive member escapes the destination: {member.filename}")
            ...

def extract_tar(archive: str, dest: str) -> None:
    with tarfile.open(archive) as tf:
        tf.extractall(dest, filter="data")    # refuses escapes, outside links, device files
```

`zipfile.ZipFile.extractall` cleans member names itself; the bug appears in hand-written loops like the one above, and in `tarfile` without a filter.

```bash
pip install -r ../requirements.txt
pytest archive-extraction
```

## Catching it at runtime

`eyalsec_guard.install(report={"file"}, project="/srv/app/uploads")` records every file written, with the line that wrote it, so a write outside the upload directory stands out. es-python reports the flow from the uploaded archive's member name to the file path. More: [path traversal in Python](https://eyalsec.com/docs/python-path-traversal-ssrf).
