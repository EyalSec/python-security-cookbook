import legacy_lib


def handle_upload(filename: str) -> str:
    # VULNERABLE: the library passes the name to a shell
    return legacy_lib.convert(filename)
