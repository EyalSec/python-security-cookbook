"""Stands in for a third-party library with a published command injection
that you cannot upgrade today."""

import subprocess


def convert(filename: str) -> str:
    return subprocess.run(f"echo converting {filename}", shell=True, capture_output=True, text=True).stdout
