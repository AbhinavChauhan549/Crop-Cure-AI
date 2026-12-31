"""
Simple inference for plant disease prediction.
"""

import os
import json
import numpy as np
import tensorflow as tf
from tensorflow import keras
from PIL import Image
from typing import Union
import io


class Predictor:
    """Simple production predictor."""

    def __init__(self, model_path: str, labels_path: str, threshold: float = 0.7):
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model not found: {model_path}")
        if not os.path.exists(labels_path):
            raise FileNotFoundError(f"Labels not found: {labels_path}")

        self.model = keras.models.load_model(model_path, compile=False)
        with open(labels_path) as f:
            self.labels = {int(k): v for k, v in json.load(f).items()}
        self.threshold = threshold

    def preprocess(self, image: Union[Image.Image, np.ndarray, bytes]) -> np.ndarray:
        if isinstance(image, bytes):
            image = Image.open(io.BytesIO(image))
        elif isinstance(image, np.ndarray):
            image = Image.fromarray(image)
        if image.mode != 'RGB':
            image = image.convert('RGB')
        image = image.resize((224, 224), Image.Resampling.LANCZOS)
        return np.expand_dims(np.array(image, dtype=np.float32) / 255.0, 0)

    def predict(self, image: Union[Image.Image, np.ndarray, bytes], top_k: int = 5):
        img = self.preprocess(image)
        preds = self.model.predict(img, verbose=0)[0]
        top = np.argsort(preds)[-top_k:][::-1]
        return [{
            'class': self.labels.get(i, f"Class_{i}"),
            'confidence': float(preds[i]),
            'healthy': 'healthy' in self.labels.get(i, '').lower()
        } for i in top]

    def predict_top(self, image: Union[Image.Image, np.ndarray, bytes]):
        result = self.predict(image, top_k=1)[0]
        return {'prediction': result, 'confident': result['confidence'] >= self.threshold, 'all': self.predict(image)}


def load_predictor(model_path="models/efficientnetb0_plantvillage.h5",
                   labels_path="config/class_labels.json", threshold=0.7):
    return Predictor(model_path, labels_path, threshold)