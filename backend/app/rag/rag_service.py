import json
import logging
from app.extensions import db
from app.models import Document, EmbeddingMetadata

logger = logging.getLogger(__name__)


class RAGService:
    """Retrieval-Augmented Generation service."""

    def __init__(self):
        self.use_demo = True  # Demo mode without external APIs

    def retrieve_context(self, query, top_k=5):
        """Retrieve relevant context for a query."""
        docs = Document.query.all()
        if not docs:
            return self._demo_context(query)

        # Simple keyword matching for demo; production would use vector similarity
        results = []
        query_lower = query.lower()
        for doc in docs:
            if doc.content:
                score = self._simple_score(query_lower, doc.content.lower())
                if score > 0:
                    results.append({
                        "document_id": doc.id,
                        "title": doc.title,
                        "doc_type": doc.doc_type,
                        "content": doc.content[:500],
                        "relevance_score": score,
                        "source": doc.source,
                    })
        results.sort(key=lambda x: x["relevance_score"], reverse=True)
        return results[:top_k] if results else self._demo_context(query)

    def _simple_score(self, query, text):
        query_words = set(query.split())
        text_words = set(text.split())
        if not query_words:
            return 0
        overlap = len(query_words & text_words)
        return overlap / len(query_words)

    def index_document(self, document_id):
        """Index a document for retrieval."""
        doc = Document.query.get(document_id)
        if not doc or not doc.content:
            return
        # Simple chunking for demo
        chunk_size = 500
        chunks = [doc.content[i:i + chunk_size] for i in range(0, len(doc.content), chunk_size)]
        for i, chunk in enumerate(chunks):
            meta = EmbeddingMetadata(
                document_id=document_id,
                chunk_index=i,
                chunk_text=chunk,
            )
            db.session.add(meta)
        doc.chunk_count = len(chunks)
        doc.indexed = True
        db.session.commit()

    def _demo_context(self, query):
        return [
            {
                "document_id": -1,
                "title": "Security Policy - Restricted Area Access",
                "doc_type": "policy",
                "content": "All personnel must badge in before entering restricted areas. Access logs are maintained for audit purposes. Unauthorized access triggers immediate security response.",
                "relevance_score": 0.85,
                "source": "Security Policy Manual",
            },
            {
                "document_id": -2,
                "title": "Previous Incident: Badge 7842 Unauthorized Access",
                "doc_type": "incident",
                "content": "On 2024-01-15, badge 7842 was used to access restricted area Zone B at 23:15. Investigation revealed badge was borrowed from its registered owner.",
                "relevance_score": 0.72,
                "source": "Historical Incident #2024-0042",
            },
        ]
