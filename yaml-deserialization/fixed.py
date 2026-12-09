import yaml

def parse(text: str):
    # FIXED: plain data only
    return yaml.safe_load(text)
