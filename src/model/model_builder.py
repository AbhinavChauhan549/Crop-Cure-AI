"""
Training script for Crop Cure AI.
"""
import tensorflow as tf
from tensorflow import keras
from .model import PlantDiseaseModel

def create_data_generators(data_dir):
    """Load dataset from directory."""
    train_ds = keras.utils.image_dataset_from_directory(
        data_dir,
        validation_split=0.2,
        subset="training",
        seed=123,
        image_size=(224, 224),
        batch_size=32
    )
    val_ds = keras.utils.image_dataset_from_directory(
        data_dir,
        validation_split=0.2,
        subset="validation",
        seed=123,
        image_size=(224, 224),
        batch_size=32
    )
    return train_ds, val_ds

def train_model(model, train_gen, val_gen, epochs=2, fine_tune_epochs=1):
    """Train the model."""
    model.model.compile(
        optimizer=keras.optimizers.Adam(1e-3),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )
    history = model.model.fit(
        train_gen,
        validation_data=val_gen,
        epochs=epochs
    )
    # Simple fine-tuning
    model.model.trainable = True
    model.model.compile(
        optimizer=keras.optimizers.Adam(1e-5),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )
    history_fine = model.model.fit(
        train_gen,
        validation_data=val_gen,
        epochs=fine_tune_epochs
    )
    return history, history_fine
