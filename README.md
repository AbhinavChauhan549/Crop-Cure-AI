# Crop Cure AI - AI Plant Disease Diagnosis & Treatment

An AI-powered system for identifying plant diseases from leaf photos and providing treatment advice.

## Quick Start

### Launch the Web App

```bash
python main.py
```

Then open your browser to `http://localhost:8501`

### CLI Diagnosis

```bash
python main.py --cli --image path/to/leaf.jpg
```

### Train the Model

```bash
python main.py --train --data data/plantvillage
```

## How It Works

1. **Photo Upload**: User uploads a leaf photo (JPG/PNG, up to 10MB)
2. **Disease Detection**: EfficientNetB0 model predicts disease with confidence score
3. **RAG Knowledge Retrieval**: LangGraph agent retrieves treatment info from trusted agricultural sources
4. **Structured Advice**: AI generates clear, actionable treatment recommendations
5. **Severity Assessment**: Risk level evaluated, expert consultation suggested for serious cases

## Technology Stack

- **Model**: EfficientNetB0 fine-tuned on PlantVillage dataset (38 disease classes)
- **Inference**: TensorFlow/Keras
- **Agent**: LangGraph with RAG (Retrieval-Augmented Generation)
- **Vector Store**: ChromaDB with SentenceTransformers embeddings
- **UI**: Streamlit
- **LLM**: Google Gemini (gemini-1.5-flash) - Free tier available

## Dataset

- PlantVillage dataset (38 crop-disease classes)
- Real field photos for testing
- 14+ crop types: Apple, Tomato, Potato, Corn, Grape, Pepper, Blueberry, Cherry, Soybean, Squash, Strawberry, Raspberry

## Directory Structure

```
Crop Cure AI/
├── config/              # YAML settings and class labels
├── src/
│   ├── model/           # EfficientNetB0 model code
│   ├── agent/           # LangGraph agent (nodes, state, graph)
│   ├── rag/             # RAG retriever and knowledge base
│   └── ui/              # Streamlit frontend
├── main.py              # Main entry point
└── requirements.txt     # Python dependencies
```

## Features

- **Accurate Diagnosis**: EfficientNetB0 achieves high accuracy on PlantVillage
- **Evidence-Based Advice**: Treatment recommendations from agricultural extension sources
- **Organic + Chemical Options**: Both natural and conventional treatment paths
- **Prevention Strategies**: Cultural practices to avoid future infections
- **Severity Assessment**: Low/Moderate/High/Critical with expert escalation
- **Multi-Platform**: Streamlit web app + CLI tool
- **Free LLM**: Uses Google Gemini free tier (gemini-1.5-flash)
- **Extensible**: Easy to add new diseases, crops, or knowledge sources

## Supported Crops & Diseases

The model recognizes 38 crop-disease combinations:

- **Apple**: Scab, Black Rot, Cedar Apple Rust, Healthy
- **Tomato**: Bacterial Spot, Early Blight, Late Blight, Leaf Mold, Septoria Spot, Spider Mites, Target Spot, Yellow Leaf Curl Virus, Mosaic Virus, Healthy
- **Potato**: Early Blight, Late Blight, Healthy
- **Corn**: Cercospora Leaf Spot, Common Rust, Northern Leaf Blight, Healthy
- **Grape**: Black Rot, Esca (Black Measles), Leaf Blight, Healthy
- **Pepper**: Bacterial Spot, Healthy
- Plus: Blueberry, Cherry, Soybean, Squash, Strawberry, Raspberry

## Configuration

Edit `config/settings.yaml` to adjust:
- Model confidence threshold
- LLM provider and model
- Knowledge base parameters
- UI settings

Edit `config/class_labels.json` to add or modify disease classes.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set your Google API key (get from https://aistudio.google.com/app/apikey):
```bash
export GOOGLE_API_KEY="your-api-key-here"
```

3. Run the app:
```bash
python main.py
```

## License

MIT License - see LICENSE file for details.

## Citation

If you use this project in your work, please cite:

```
@software{crop_cure_ai_2026,
  title = {Crop Cure AI: AI-Powered Plant Disease Diagnosis & Treatment},
  author = {Development Team},
  year = {2026},
  url = {https://github.com/your-org/crop-cure-ai}
}
```