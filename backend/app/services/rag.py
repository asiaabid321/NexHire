"""RAG : indexation d'un CV dans FAISS (via LangChain) et récupération des passages pertinents."""
import re
import warnings

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.services.embeddings import obtenir_embeddings
from app.services.textes import normaliser, variantes, contient_terme

warnings.filterwarnings("ignore", message=".*langchain-community.*")
from langchain_community.vectorstores import FAISS  # noqa: E402


def decouper(texte: str) -> list[str]:
    decoupeur = RecursiveCharacterTextSplitter(
        chunk_size=350, chunk_overlap=60, separators=["\n\n", "\n", ". ", " ", ""]
    )
    return [c.strip() for c in decoupeur.split_text(texte) if len(c.strip()) > 3]


def construire_index(texte_cv: str):
    chunks = decouper(texte_cv) or [texte_cv[:350] or "vide"]
    return FAISS.from_texts(chunks, obtenir_embeddings())


def passages(index, requete: str, k: int = 3) -> list[str]:
    """Top-k passages : recherche vectorielle FAISS puis léger reclassement lexical."""
    candidats = index.similarity_search_with_score(requete, k=min(8, index.index.ntotal))
    termes = variantes(requete)
    mots_requete = {m for m in re.findall(r"[a-z0-9+#.]{3,}", normaliser(requete))}

    def score(item) -> float:
        doc, distance = item
        n = normaliser(doc.page_content)
        bonus = 0.0
        if any(contient_terme(n, t) for t in termes):
            bonus += 1.0
        if mots_requete:
            bonus += 0.4 * sum(1 for m in mots_requete if m in n) / len(mots_requete)
        return bonus - float(distance)  # distance L2 : plus petite = plus proche

    classes = sorted(candidats, key=score, reverse=True)
    return [d.page_content for d, _ in classes[:k]]
