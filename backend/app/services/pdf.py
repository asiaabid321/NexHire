import re
from io import BytesIO

from pypdf import PdfReader
from pypdf.errors import PyPdfError


class PDFError(Exception):
    pass


def extraire_texte(contenu: bytes) -> str:
    if not contenu.startswith(b"%PDF"):
        raise PDFError("Le fichier n'est pas un PDF valide")
    try:
        lecteur = PdfReader(BytesIO(contenu))
        if lecteur.is_encrypted:
            raise PDFError("Le PDF est protégé par un mot de passe")
        pages = [(p.extract_text() or "") for p in lecteur.pages[:15]]
    except PDFError:
        raise
    except (PyPdfError, ValueError, KeyError, OSError):
        raise PDFError("Impossible de lire ce PDF (fichier corrompu)")
    texte = "\n".join(pages)
    texte = re.sub(r"[ \t]+", " ", texte)
    texte = re.sub(r"\n{3,}", "\n\n", texte).strip()
    if len(texte) < 40:
        raise PDFError("Aucun texte détecté : le PDF semble être un scan (OCR non pris en charge)")
    return texte
