from tensorflow.keras.models import load_model
from pathlib import Path

_model = None

def get_model(model_path):
    global _model
    if _model is None:
        _model = load_model(model_path, safe_mode=False)
    return _model
