"""
Simple LangGraph nodes for the Crop Cure AI agent.
"""

import re
from typing import List
from langchain_core.messages import HumanMessage, SystemMessage

from .state import State, Prediction, Advice, Severity


def get_predictor():
    from src.model.inference import load_predictor
    return load_predictor()


def get_retriever():
    from src.rag.retriever import get_retriever
    return get_retriever()


def get_llm():
    from src.agent.llm_client import get_llm
    return get_llm()


def diagnose(state: State) -> State:
    """Run disease classification."""
    try:
        predictor = get_predictor()
        img = state.get('image_bytes')
        if not img:
            state['error'] = "No image provided"
            return state

        result = predictor.predict_top(img)
        top = result['prediction']

        # Parse crop/disease from class name
        parts = top['class'].split('___')
        crop = parts[0].replace('_', ' ') if parts else 'Unknown'
        disease = parts[1].replace('_', ' ') if len(parts) > 1 else 'Unknown'

        state['prediction'] = Prediction(
            crop=crop, disease=disease,
            confidence=top['confidence'],
            healthy=top['healthy'],
            confident=result['confident']
        )
        if not result['confident']:
            state['needs_clearer'] = True
            state['messages'].append({'role': 'assistant',
                'content': f"Low confidence ({top['confidence']:.1%}). Please provide a clearer photo."})
    except Exception as e:
        state['error'] = f"Diagnosis failed: {e}"
    return state


def retrieve_knowledge(state: State) -> State:
    """Retrieve relevant agricultural knowledge."""
    pred = state.get('prediction')
    if not pred:
        state['error'] = "No prediction for knowledge retrieval"
        return state

    try:
        retriever = get_retriever()
        query = f"{pred.disease} {pred.crop} treatment prevention"
        if state.get('crop_hint'):
            query += f" {state['crop_hint']}"
        chunks = retriever.retrieve(query, top_k=5)
        state['knowledge'] = chunks
    except Exception as e:
        state['error'] = f"Knowledge retrieval failed: {e}"
    return state


def generate_advice(state: State) -> State:
    """Generate treatment advice using LLM."""
    pred = state.get('prediction')
    chunks = state.get('knowledge', [])
    if not pred:
        state['error'] = "No prediction for advice"
        return state

    try:
        llm = get_llm()
        context = "\n".join(c['content'] for c in chunks)
        sources = list(set(c['metadata'].get('source', '') for c in chunks))

        prompt = f"""Diagnosis: {pred.disease} on {pred.crop} (Confidence: {pred.confidence:.1%})
Healthy: {pred.healthy}

Knowledge:
{context}

Give brief treatment advice with:
- Summary (2 sentences)
- Organic options (bullet list)
- Chemical options (bullet list)
- Prevention (bullet list)
- When to consult expert (1 sentence)
- Severity: Low/Moderate/High/Critical"""

        resp = llm.invoke([SystemMessage(content="You are an agricultural expert. Be concise and practical."),
                           HumanMessage(content=prompt)])

        text = resp.content
        state['advice'] = Advice(
            disease=pred.disease, crop=pred.crop,
            summary=_extract(text, "Summary"),
            organic=_list_items(text, "Organic"),
            chemical=_list_items(text, "Chemical"),
            prevention=_list_items(text, "Prevention"),
            expert=_extract(text, "Expert") or "Consult local expert for severe cases.",
            sources=sources,
            severity=_severity(pred.disease, pred.confidence)
        )
        state['messages'].append({'role': 'assistant', 'content': _format(state['advice'])})
    except Exception as e:
        state['error'] = f"Advice failed: {e}"
    return state


def request_clearer(state: State) -> State:
    state['messages'].append({'role': 'assistant',
        'content': "Low confidence. Please retake photo with better lighting, single leaf, no shadows."})
    return state


def escalate(state: State) -> State:
    pred = state.get('prediction')
    state['messages'].append({'role': 'assistant',
        'content': f"⚠️ {pred.disease} on {pred.crop} may need expert attention. Consult agricultural extension officer."})
    return state


def _extract(text: str, section: str) -> str:
    m = re.search(rf"{section}[:]\s*(.+?)(?=\n[A-Z]|\n-|\Z)", text, re.IGNORECASE | re.DOTALL)
    return m.group(1).strip() if m else ""


def _list_items(text: str, section: str) -> List[str]:
    sec = _extract(text, section)
    return [l.strip() for l in re.split(r'\n- |\n• ', sec) if l.strip()] if sec else []


def _severity(disease: str, conf: float) -> Severity:
    d = disease.lower()
    for kw in ['virus', 'blight', 'greening']:
        if kw in d: return Severity.CRITICAL
    for kw in ['rust', 'spot', 'mildew', 'rot', 'scab']:
        if kw in d: return Severity.HIGH if conf > 0.8 else Severity.MODERATE
    for kw in ['mosaic', 'curl']:
        if kw in d: return Severity.LOW
    return Severity.MODERATE


def _format(a: Advice) -> str:
    return f"""## {a.disease} on {a.crop} ({a.severity.value.upper()})
**Summary:** {a.summary}

**🌿 Organic:** {'; '.join(a.organic) if a.organic else 'N/A'}
**🧪 Chemical:** {'; '.join(a.chemical) if a.chemical else 'N/A'}
**🛡️ Prevention:** {'; '.join(a.prevention) if a.prevention else 'N/A'}
**👨‍🌾 Expert:** {a.expert}
**Sources:** {', '.join(a.sources) if a.sources else 'N/A'}"""


# Routing
def route(state: State) -> str:
    if state.get('error'): return "end"
    if state.get('needs_clearer'): return "clearer"
    return "retrieve"


def after_advice(state: State) -> str:
    a = state.get('advice')
    if a and a.severity in (Severity.HIGH, Severity.CRITICAL):
        return "escalate"
    return "end"