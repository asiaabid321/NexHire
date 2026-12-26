"""Petits outils de normalisation de texte, communs à tous les services."""
import re
import unicodedata


def normaliser(texte: str) -> str:
    """Minuscules, sans accents, espaces compactés (on garde + # . pour c++, c#, node.js)."""
    texte = unicodedata.normalize("NFKD", texte or "")
    texte = "".join(c for c in texte if not unicodedata.combining(c)).lower()
    texte = texte.replace("’", "'")
    texte = re.sub(r"[^\w+#.'/ \n-]", " ", texte)
    return re.sub(r"[ \t]+", " ", texte).strip()


def contient_terme(texte_norm: str, terme_norm: str) -> bool:
    """Recherche d'un mot ou d'une expression entière (pas au milieu d'un autre mot)."""
    if not terme_norm:
        return False
    motif = r"(?<![a-z0-9+#])" + re.escape(terme_norm) + r"(?![a-z0-9+#])"
    return re.search(motif, texte_norm) is not None


GROUPES_ALIAS = [
    {"javascript", "js"},
    {"typescript"},
    {"postgresql", "postgres", "psql"},
    {"machine learning", "ml", "apprentissage automatique"},
    {"deep learning", "apprentissage profond"},
    {"intelligence artificielle", "ia", "ai"},
    {"react", "reactjs", "react.js"},
    {"node", "nodejs", "node.js"},
    {"vue", "vuejs", "vue.js"},
    {"angular", "angularjs"},
    {"scikit-learn", "sklearn", "scikit learn"},
    {"tensorflow"},
    {"c++", "cpp"},
    {"c#", "csharp"},
    {".net", "dotnet", "asp.net"},
    {"base de donnees", "bases de donnees", "database", "sgbd"},
    {"traitement d'images", "traitement d'image", "image processing", "imagerie"},
    {"vision par ordinateur", "computer vision"},
    {"travail en equipe", "esprit d'equipe", "teamwork"},
    {"gestion de projet", "project management"},
    {"api rest", "rest api", "restful", "api"},
    {"ci/cd", "cicd", "integration continue"},
    {"nlp", "traitement du langage naturel"},
    {"llm", "large language model", "modeles de langage"},
]


def variantes(terme: str) -> set[str]:
    base = normaliser(terme)
    resultat = {base}
    for suffixe in (".js", " js", "js"):
        if base.endswith(suffixe) and len(base) > len(suffixe) + 1:
            resultat.add(base[: -len(suffixe)].strip())
    for groupe in GROUPES_ALIAS:
        if resultat & groupe:
            resultat |= groupe
    return {v for v in resultat if v}
