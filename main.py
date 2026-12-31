#!/usr/bin/env python
"""
Crop Cure AI - Main Application Entry Point

Run the Streamlit app:
    python main.py

Run CLI diagnosis:
    python main.py --cli --image path/to/leaf.jpg

Run model training:
    python main.py --train --data data/plantvillage
"""

import argparse
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))


def run_streamlit():
    """Launch the Streamlit web application."""
    import subprocess
    streamlit_path = Path(__file__).parent / "src" / "ui" / "streamlit_app.py"
    subprocess.run(["streamlit", "run", str(streamlit_path)])


def run_cli_diagnosis(image_path: str, crop_hint: str = None, location_hint: str = None):
    """Run diagnosis from command line."""
    from src.model.inference import load_predictor
    from src.agent.graph import run_diagnosis

    print(f"Loading model...")
    predictor = load_predictor()

    print(f"Analyzing image: {image_path}")
    with open(image_path, 'rb') as f:
        image_bytes = f.read()

    result = predictor.predict_single(image_bytes)
    prediction = result['prediction']

    print(f"\n{'='*50}")
    print(f"DIAGNOSIS RESULT")
    print(f"{'='*50}")
    print(f"Crop: {prediction['crop']}")
    print(f"Disease: {prediction['disease']}")
    print(f"Confidence: {prediction['confidence']:.1%}")
    print(f"Healthy: {prediction['is_healthy']}")
    print(f"Meets Threshold: {result['meets_threshold']}")

    if not result['meets_threshold']:
        print("\n⚠️ Low confidence - consider retaking photo")
        return

    print(f"\nRunning treatment advisory agent...")
    final_state = run_diagnosis(
        image_bytes=image_bytes,
        crop_hint=crop_hint,
        location_hint=location_hint
    )

    advice = final_state.get('treatment_advice')
    if advice:
        print(f"\n{'='*50}")
        print(f"TREATMENT ADVICE")
        print(f"{'='*50}")
        print(f"Severity: {advice.severity.value if hasattr(advice.severity, 'value') else advice.severity}")
        print(f"Summary: {advice.summary}")

        if advice.organic_options:
            print(f"\n🌿 Organic Options:")
            for opt in advice.organic_options:
                print(f"  - {opt}")

        if advice.chemical_options:
            print(f"\n🧪 Chemical Options:")
            for opt in advice.chemical_options:
                print(f"  - {opt}")

        if advice.prevention:
            print(f"\n🛡️ Prevention:")
            for prev in advice.prevention:
                print(f"  - {prev}")

        print(f"\n👨‍🌾 When to Consult Expert:")
        print(f"  {advice.when_to_consult_expert}")

        if advice.sources:
            print(f"\n📚 Sources:")
            for src in advice.sources:
                print(f"  - {src}")


def run_training(data_dir: str, epochs: int = 20, fine_tune_epochs: int = 10):
    """Train the model."""
    from src.model.model_builder import PlantDiseaseModel, create_data_generators, train_model

    print(f"Preparing data from {data_dir}...")
    train_gen, val_gen = create_data_generators(data_dir)

    print(f"Building model...")
    model = PlantDiseaseModel(
        input_shape=(224, 224, 3),
        num_classes=38,
        model_path="models/efficientnetb0_plantvillage.h5",
        class_labels_path="config/class_labels.json"
    )

    print(f"Starting training for {epochs} epochs...")
    history, history_fine = train_model(
        model,
        train_gen,
        val_gen,
        epochs=epochs,
        fine_tune_epochs=fine_tune_epochs
    )

    print(f"Training complete!")
    model.save_model("models/efficientnetb0_plantvillage.h5")


def run_index_knowledge():
    """Index the knowledge base into ChromaDB."""
    from src.rag.retriever import get_retriever

    print("Indexing knowledge base...")
    retriever = get_retriever()

    stats = retriever.get_collection_stats()
    print(f"Indexing complete!")
    print(f"Total chunks: {stats['total_chunks']}")
    print(f"Unique crops: {stats['unique_crops']}")
    print(f"Unique diseases: {stats['unique_diseases']}")


def setup_directories():
    """Create necessary directories."""
    dirs = [
        "models",
        "data/chroma_db",
        "data/knowledge_base",
        "data/raw",
        "data/processed",
        "logs"
    ]
    for d in dirs:
        Path(d).mkdir(parents=True, exist_ok=True)
    print("Directories created.")


def main():
    parser = argparse.ArgumentParser(
        description="Crop Cure AI - AI Plant Disease Diagnosis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                    # Launch Streamlit web app
  python main.py --cli --image leaf.jpg
  python main.py --train --data data/plantvillage
  python main.py --index-kb         # Index knowledge base
  python main.py --setup            # Create directories
        """
    )

    parser.add_argument('--cli', action='store_true', help='Run CLI diagnosis')
    parser.add_argument('--image', type=str, help='Image path for CLI diagnosis')
    parser.add_argument('--crop', type=str, help='Crop hint for CLI')
    parser.add_argument('--location', type=str, help='Location hint for CLI')
    parser.add_argument('--train', action='store_true', help='Train model')
    parser.add_argument('--data', type=str, help='Training data directory')
    parser.add_argument('--epochs', type=int, default=20, help='Training epochs')
    parser.add_argument('--fine-tune-epochs', type=int, default=10, help='Fine-tuning epochs')
    parser.add_argument('--index-kb', action='store_true', help='Index knowledge base')
    parser.add_argument('--setup', action='store_true', help='Create directories')

    args = parser.parse_args()

    # Default to Streamlit if no args
    if len(sys.argv) == 1:
        print("Starting Crop Cure AI Streamlit app...")
        run_streamlit()
        return

    if args.setup:
        setup_directories()

    if args.index_kb:
        run_index_knowledge()

    if args.train:
        if not args.data:
            parser.error("--train requires --data")
        run_training(args.data, args.epochs, args.fine_tune_epochs)

    if args.cli:
        if not args.image:
            parser.error("--cli requires --image")
        run_cli_diagnosis(args.image, args.crop, args.location)


if __name__ == "__main__":
    main()