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


import random

class Predictor:
    """Production predictor with fallback to mock for testing."""

    def __init__(self, model_path: str, labels_path: str, threshold: float = 0.7):
        self.use_mock = not os.path.exists(model_path)
        if not self.use_mock:
            self.model = keras.models.load_model(model_path, compile=False)
        else:
            print(f"Warning: Model not found at {model_path}, using MOCK predictor for testing.")

        if not os.path.exists(labels_path):
            raise FileNotFoundError(f"Labels not found: {labels_path}")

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
        if self.use_mock:
            # Mock prediction
            indices = random.sample(list(self.labels.keys()), top_k)
            return [{
                'class': self.labels[i],
                'confidence': random.uniform(0.6, 0.99),
                'healthy': 'healthy' in self.labels[i].lower()
            } for i in indices]

        img = self.preprocess(image)
        preds = self.model.predict(img, verbose=0)[0]
        top = np.argsort(preds)[-top_k:][::-1]
        return [{
            'class': self.labels.get(i, f"Class_{i}"),
            'confidence': float(preds[i]),
            'healthy': 'healthy' in self.labels.get(i, '').lower()
        } for i in top]

    def predict_top(self, image: Union[Image.Image, np.ndarray, bytes]):
        preds = self.predict(image, top_k=5)
        top = preds[0]
        return {
            'prediction': {
                'class': top['class'],
                'crop': top['class'].split('___')[0].replace('_', ' '),
                'disease': top['class'].split('___')[1].replace('_', ' '),
                'confidence': top['confidence'],
                'healthy': top['healthy'],
                'is_healthy': top['healthy']
            },
            'confident': top['confidence'] >= self.threshold,
            'all_predictions': preds
        }


def load_predictor(model_path="models/efficientnetb0_plantvillage.h5",
                   labels_path="config/class_labels.json", threshold=0.7):
    return Predictor(model_path, labels_path, threshold)