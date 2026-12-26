"""Embeddings utilisés par FAISS.

Par défaut : embeddings « hachés » (mots + n-grammes de caractères), 100 % locaux, sans
téléchargement ni clé API. Pour de meilleurs résultats sémantiques : EMBEDDING_BACKEND=sbert
(+ pip install sentence-transformers).
"""
import math
import re
import zlib
from functools import lru_cache

from langchain_core.embeddings import Embeddings

from app import config
from app.services.textes import normaliser

DIM = 1024


class HashingEmbeddings(Embeddings):
    def _vecteur(self, texte: str) -> list[float]:
        v = [0.0] * DIM
        mots = re.findall(r"[a-z0-9+#.]+", normaliser(texte))
        traits: list[tuple[str, float]] = [(m, 1.0) for m in mots]
        traits += [(a + "_" + b, 0.7) for a, b in zip(mots, mots[1:])]
        for m in mots:
            if len(m) >= 4:
                traits += [("#" + m[i : i + 4], 0.35) for i in range(len(m) - 3)]
        for trait, poids in traits:
            v[zlib.crc32(trait.encode()) % DIM] += poids
        v = [math.log1p(x) for x in v]
        norme = math.sqrt(sum(x * x for x in v)) or 1.0
        return [x / norme for x in v]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._vecteur(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._vecteur(text)


class SbertEmbeddings(Embeddings):
    def __init__(self):
        from sentence_transformers import SentenceTransformer

        self.modele = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

    def embed_documents(self, texts):
        return self.modele.encode(texts, normalize_embeddings=True).tolist()

    def embed_query(self, text):
        return self.modele.encode([text], normalize_embeddings=True)[0].tolist()


@lru_cache(maxsize=1)
def obtenir_embeddings() -> Embeddings:
    if config.EMBEDDING_BACKEND == "sbert":
        try:
            return SbertEmbeddings()
        except Exception:  # bibliothèque absente ou modèle non téléchargeable
            pass
    return HashingEmbeddings()
