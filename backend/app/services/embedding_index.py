import os
import numpy as np
from typing import List, Tuple
from openai import OpenAI

EMBED_MODEL = "text-embedding-3-small"  # 1536 dims, fast
_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def _embed_raw(texts: List[str]) -> np.ndarray:
    """Return raw (unnormalized) embeddings: shape (N, D)."""
    resp = _client.embeddings.create(model=EMBED_MODEL, input=texts)
    vecs = np.array([d.embedding for d in resp.data], dtype=np.float32)
    return vecs

def embed_normalized(text: str) -> np.ndarray:
    """Return a single L2-normalized embedding: shape (D,)."""
    v = _embed_raw([text])[0]
    n = np.linalg.norm(v)
    return v / (n if n > 0 else 1.0)

class TramiteIndex:
    """
    Precompute normalized keyword matrix so that matrix @ q_vec = cosine similarity.
    """
    def __init__(self, entries: List[dict]):
        self.entries = entries
        self.keywords = [e["palabra_clave"] for e in entries]
        self.categories = [e["categoria"] for e in entries]

        mat = _embed_raw(self.keywords)  # (N, D)
        norms = np.linalg.norm(mat, axis=1, keepdims=True)
        norms = np.clip(norms, 1e-8, None)
        self.matrix = mat / norms  # (N, D) normalized rows

    def most_similar_dot(self, q_vec: np.ndarray) -> Tuple[int, float]:
        """
        q_vec must be L2-normalized shape (D,). Returns (idx, cosine_sim).
        """
        sims = self.matrix @ q_vec  # (N,)
        idx = int(np.argmax(sims))
        return idx, float(sims[idx])

   