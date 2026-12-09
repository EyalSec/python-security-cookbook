import yaml

def parse(text: str):
    # VULNERABLE: !!python/object/apply runs a function
    return yaml.load(text, Loader=yaml.UnsafeLoader)
