"""
ChromaDB-based RAG retriever for agricultural knowledge.
"""

import os
import json
from typing import List, Dict, Any, Optional
from pathlib import Path

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

from .knowledge_base import PLANT_DISEASE_KNOWLEDGE, search_knowledge


_retriever_instance = None


class AgriculturalKnowledgeRetriever:
    """RAG retriever using ChromaDB for plant disease knowledge."""

    def __init__(
        self,
        persist_dir: str = "data/chroma_db",
        collection_name: str = "plant_disease_knowledge",
        embedding_model: str = "all-MiniLM-L6-v2",
        chunk_size: int = 500,
        chunk_overlap: int = 50
    ):
        self.persist_dir = persist_dir
        self.collection_name = collection_name
        self.embedding_model_name = embedding_model
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        # Initialize embedding model
        self.embedding_model = SentenceTransformer(embedding_model)

        # Initialize ChromaDB
        self.client = chromadb.PersistentClient(
            path=persist_dir,
            settings=Settings(anonymized_telemetry=False)
        )

        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )

        # Index knowledge base if empty
        if self.collection.count() == 0:
            self._index_knowledge_base()

    def _index_knowledge_base(self):
        """Index the agricultural knowledge base into ChromaDB."""
        print("Indexing agricultural knowledge base...")

        documents = []
        metadatas = []
        ids = []

        for disease_key, info in PLANT_DISEASE_KNOWLEDGE.items():
            # Create chunks from different sections
            sections = [
                ("overview", f"{info['crop']} - {info['disease']}: {info.get('pathogen', '')}"),
                ("symptoms", "Symptoms: " + "; ".join(info.get('symptoms', []))),
                ("causes", "Causes: " + "; ".join(info.get('causes', []))),
                ("organic_treatments", "Organic Treatments: " + "; ".join(info.get('organic_treatments', []))),
                ("chemical_treatments", "Chemical Treatments: " + "; ".join(info.get('chemical_treatments', []))),
                ("prevention", "Prevention: " + "; ".join(info.get('prevention', [])))
            ]

            for section_name, content in sections:
                if len(content.strip()) > 20:  # Only index non-empty sections
                    # Split long content into chunks
                    chunks = self._split_text(content)
                    for i, chunk in enumerate(chunks):
                        chunk_id = f"{disease_key}_{section_name}_{i}"
                        ids.append(chunk_id)
                        documents.append(chunk)
                        metadatas.append({
                            "disease_key": disease_key,
                            "crop": info['crop'],
                            "disease": info['disease'],
                            "section": section_name,
                            "severity": info.get('severity', 'moderate'),
                            "source": ", ".join(info.get('sources', []))
                        })

        # Generate embeddings
        print(f"Generating embeddings for {len(documents)} chunks...")
        embeddings = self.embedding_model.encode(documents, show_progress_bar=True)

        # Add to collection in batches
        batch_size = 100
        for i in range(0, len(documents), batch_size):
            end = min(i + batch_size, len(documents))
            self.collection.add(
                ids=ids[i:end],
                documents=documents[i:end],
                embeddings=embeddings[i:end].tolist(),
                metadatas=metadatas[i:end]
            )

        print(f"Indexed {len(documents)} knowledge chunks")

    def _split_text(self, text: str) -> List[str]:
        """Split text into overlapping chunks."""
        if len(text) <= self.chunk_size:
            return [text]

        chunks = []
        start = 0
        while start < len(text):
            end = min(start + self.chunk_size, len(text))
            # Try to break at sentence boundary
            if end < len(text):
                last_period = text.rfind('.', start, end)
                if last_period > start + self.chunk_size // 2:
                    end = last_period + 1
            chunks.append(text[start:end].strip())
            start = end - self.chunk_overlap

        return chunks

    def retrieve(self, query: str, top_k: int = 5, filter_metadata: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """
        Retrieve relevant knowledge chunks for a query.

        Args:
            query: Search query
            top_k: Number of results to return
            filter_metadata: Optional metadata filter (e.g., {"crop": "Tomato"})

        Returns:
            List of chunks with content, metadata, and relevance scores
        """
        # Generate query embedding
        query_embedding = self.embedding_model.encode([query])[0]

        # Search
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=top_k,
            where=filter_metadata,
            include=["documents", "metadatas", "distances"]
        )

        # Format results
        chunks = []
        if results['documents'] and results['documents'][0]:
            for i in range(len(results['documents'][0])):
                chunks.append({
                    'content': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'score': 1 - results['distances'][0][i]  # Convert distance to similarity
                })

        return chunks

    def retrieve_by_disease(self, disease_key: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """Retrieve all chunks for a specific disease."""
        results = self.collection.get(
            where={"disease_key": disease_key},
            include=["documents", "metadatas"]
        )

        chunks = []
        if results['documents']:
            for i in range(len(results['documents'])):
                chunks.append({
                    'content': results['documents'][i],
                    'metadata': results['metadatas'][i],
                    'score': 1.0
                })

        return chunks[:top_k]

    def add_custom_knowledge(self, content: str, metadata: Dict[str, Any], doc_id: str = None):
        """Add custom knowledge to the database."""
        if doc_id is None:
            import uuid
            doc_id = str(uuid.uuid4())

        embedding = self.embedding_model.encode([content])[0]

        self.collection.add(
            ids=[doc_id],
            documents=[content],
            embeddings=[embedding.tolist()],
            metadatas=[metadata]
        )

    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the collection."""
        count = self.collection.count()
        # Get sample of metadata to understand distribution
        sample = self.collection.peek(limit=min(100, count))

        crops = set()
        diseases = set()
        sections = set()

        if sample['metadatas']:
            for meta in sample['metadatas']:
                crops.add(meta.get('crop', ''))
                diseases.add(meta.get('disease', ''))
                sections.add(meta.get('section', ''))

        return {
            'total_chunks': count,
            'unique_crops': len(crops),
            'unique_diseases': len(diseases),
            'sections': list(sections),
            'sample_crops': list(crops)[:10]
        }


def get_retriever(
    persist_dir: str = "data/chroma_db",
    collection_name: str = "plant_disease_knowledge",
    embedding_model: str = "all-MiniLM-L6-v2"
) -> AgriculturalKnowledgeRetriever:
    """Get or create the retriever instance."""
    global _retriever_instance

    if _retriever_instance is None:
        _retriever_instance = AgriculturalKnowledgeRetriever(
            persist_dir=persist_dir,
            collection_name=collection_name,
            embedding_model=embedding_model
        )

    return _retriever_instance


def reset_retriever():
    """Reset the cached retriever."""
    global _retriever_instance
    _retriever_instance = None


class HybridRetriever:
    """Hybrid retriever combining vector search with keyword search."""

    def __init__(self, vector_retriever: AgriculturalKnowledgeRetriever):
        self.vector_retriever = vector_retriever

    def retrieve(self, query: str, top_k: int = 5, filter_metadata: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """Retrieve using both vector and keyword search, then merge."""
        # Vector search
        vector_results = self.vector_retriever.retrieve(query, top_k=top_k, filter_metadata=filter_metadata)

        # Keyword search from knowledge base
        keyword_results = search_knowledge(query, top_k=top_k)

        # Convert keyword results to same format
        keyword_chunks = []
        for kr in keyword_results:
            for section in ['symptoms', 'causes', 'organic_treatments', 'chemical_treatments', 'prevention']:
                if kr.get(section):
                    content = f"{section.replace('_', ' ').title()}: " + "; ".join(kr[section])
                    keyword_chunks.append({
                        'content': content,
                        'metadata': {
                            'disease_key': kr['disease_key'],
                            'crop': kr['crop'],
                            'disease': kr['disease'],
                            'section': section,
                            'severity': kr.get('severity', 'moderate'),
                            'source': ", ".join(kr.get('sources', []))
                        },
                        'score': kr['relevance_score'] / 10.0  # Normalize
                    })

        # Merge and deduplicate by content similarity
        all_results = vector_results + keyword_chunks

        # Simple deduplication: keep highest score for similar content
        seen_content = set()
        unique_results = []
        for result in sorted(all_results, key=lambda x: x['score'], reverse=True):
            # Use first 100 chars as dedup key
            content_key = result['content'][:100]
            if content_key not in seen_content:
                seen_content.add(content_key)
                unique_results.append(result)

        return unique_results[:top_k]


if __name__ == "__main__":
    # Test retriever
    retriever = get_retriever()

    # Print stats
    stats = retriever.get_collection_stats()
    print("Collection Stats:")
    for k, v in stats.items():
        print(f"  {k}: {v}")

    # Test retrieval
    print("\nTest retrieval for 'tomato late blight':")
    results = retriever.retrieve("tomato late blight treatment", top_k=3)
    for r in results:
        print(f"  [{r['score']:.3f}] {r['metadata']['crop']} - {r['metadata']['disease']} ({r['metadata']['section']})")
        print(f"    {r['content'][:150]}...")