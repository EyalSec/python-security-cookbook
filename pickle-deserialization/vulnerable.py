import pickle

def load_session(blob: bytes):
    # VULNERABLE: a crafted pickle runs code while loading
    return pickle.loads(blob)
