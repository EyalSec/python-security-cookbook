import importlib


def load_plugin(name: str):
    # VULNERABLE: importing a package runs its code with all of your program's rights
    return importlib.import_module(name)
