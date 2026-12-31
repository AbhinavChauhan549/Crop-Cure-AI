"""
Simple EfficientNetB0 model for plant disease classification.
"""

import os
import json
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, applications
from typing import Tuple, List, Optional
import numpy as np


class PlantDiseaseModel:
    """EfficientNetB0 model for plant disease classification."""

    def __init__(
        self,
        input_shape: Tuple[int, int, int] = (224, 224, 3),
        num_classes: int = 38,
        confidence_threshold: float = 0.7,
        model_path: Optional[str] = None,
        class_labels_path: Optional[str] = None
    ):
        self.input_shape = input_shape
        self.num_classes = num_classes
        self.confidence_threshold = confidence_threshold
        self.model_path = model_path
        self.class_labels = {}

        if class_labels_path and os.path.exists(class_labels_path):
            self.load_class_labels(class_labels_path)

        if model_path and os.path.exists(model_path):
            self.load_model(model_path)
        else:
            self.build_model()

    def build_model(self):
        """Build EfficientNetB0 with custom classification head."""
        base = applications.EfficientNetB0(
            weights='imagenet', include_top=False, input_shape=self.input_shape
        )
        base.trainable = False

        inputs = keras.Input(shape=self.input_shape)
        x = base(inputs, training=False)
        x = layers.GlobalAveragePooling2D()(x)
        x = layers.Dropout(0.3)(x)
        x = layers.Dense(256, activation='relu')(x)
        x = layers.Dropout(0.2)(x)
        outputs = layers.Dense(self.num_classes, activation='softmax')(x)

        self.model = keras.Model(inputs, outputs)
        self.model.compile(
            optimizer=keras.optimizers.Adam(1e-3),
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )

    def load_class_labels(self, path: str):
        with open(path) as f:
            self.class_labels = {int(k): v for k, v in json.load(f).items()}

    def load_model(self, path: str):
        self.model = keras.models.load_model(path)

    def save_model(self, path: str):
        self.model.save(path)

    def preprocess(self, image: np.ndarray) -> np.ndarray:
        image = tf.image.resize(image, self.input_shape[:2]) / 255.0
        return tf.expand_dims(image, 0)

    def predict(self, image: np.ndarray, top_k: int = 3) -> List[dict]:
        if len(image.shape) == 3:
            image = self.preprocess(image)
        preds = self.model.predict(image, verbose=0)[0]
        top_idx = np.argsort(preds)[-top_k:][::-1]
        return [{
            'class': self.class_labels.get(i, f"Class_{i}"),
            'confidence': float(preds[i]),
            'healthy': 'healthy' in self.class_labels.get(i, '').lower()
        } for i in top_idx]

    def predict_top(self, image: np.ndarray) -> dict:
        result = self.predict(image, top_k=1)[0]
        return {
            'prediction': result,
            'confident': result['confidence'] >= self.confidence_threshold,
            'all': self.predict(image, top_k=5)
        }


def create_model(input_shape=(224, 224, 3), num_classes=38):
    """Quick model creation for training."""
    base = applications.EfficientNetB0(
        weights='imagenet', include_top=False, input_shape=input_shape
    )
    base.trainable = False
    x = layers.GlobalAveragePooling2D()(base.output)
    x = layers.Dropout(0.3)(x)
    x = layers.Dense(256, activation='relu')(x)
    x = layers.Dropout(0.2)(x)
    outputs = layers.Dense(num_classes, activation='softmax')(x)
    model = keras.Model(base.input, outputs)
    model.compile(optimizer=keras.optimizers.Adam(1e-3),
                  loss='sparse_categorical_crossentropy', metrics=['accuracy'])
    return model