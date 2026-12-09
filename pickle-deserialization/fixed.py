import io
import json
import pickle

def load_session(blob: bytes):
    # FIXED: data-only format
    return json.loads(blob)

class SafeUnpickler(pickle.Unpickler):
    ALLOWED = {("builtins", "dict"), ("builtins", "list"), ("builtins", "str"), ("builtins", "int")}

    def find_class(self, module, name):
        if (module, name) not in self.ALLOWED:
            raise pickle.UnpicklingError(f"forbidden class {module}.{name}")
        return super().find_class(module, name)

def load_legacy(blob: bytes):
    return SafeUnpickler(io.BytesIO(blob)).load()
