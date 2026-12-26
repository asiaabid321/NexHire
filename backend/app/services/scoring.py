"""Calcul des scores et du niveau de correspondance (règles simples et explicables)."""

POINTS = {"satisfait": 1.0, "partiel": 0.5, "non_satisfait": 0.0}

# catégorie de critère -> (dimension, poids dans la dimension)
DIMENSIONS = {
    "competence_obligatoire": ("competences", 2.0),
    "competence_souhaitee": ("competences", 1.0),
    "technologie": ("technologies", 1.0),
    "experience": ("experience", 1.0),
    "formation": ("formation", 1.0),
}
POIDS_DIMENSIONS = {"competences": 0.40, "technologies": 0.20, "experience": 0.25, "formation": 0.15}
SEUIL_FORTE, SEUIL_MOYENNE = 75, 50

LIBELLES_CATEGORIES = {
    "competence_obligatoire": "compétence obligatoire",
    "competence_souhaitee": "compétence souhaitée",
    "technologie": "technologie",
    "experience": "expérience",
    "formation": "formation",
}


def calculer(evaluations: list[dict]) -> dict:
    somme: dict[str, float] = {}
    poids: dict[str, float] = {}
    for ev in evaluations:
        dim, w = DIMENSIONS[ev["categorie"]]
        somme[dim] = somme.get(dim, 0.0) + w * POINTS[ev["statut"]]
        poids[dim] = poids.get(dim, 0.0) + w
    scores = {d: round(100 * somme[d] / poids[d]) for d in poids}

    total_poids = sum(POIDS_DIMENSIONS[d] for d in scores) or 1.0
    global_ = round(sum(scores[d] * POIDS_DIMENSIONS[d] for d in scores) / total_poids) if scores else 0

    manque_obligatoire = any(
        e["categorie"] == "competence_obligatoire" and e["statut"] == "non_satisfait" for e in evaluations
    )
    if global_ >= SEUIL_FORTE and not manque_obligatoire:
        niveau = "forte"
    elif global_ >= SEUIL_MOYENNE:
        niveau = "moyenne"
    else:
        niveau = "faible"
    return {"scores": scores, "score_global": float(global_), "niveau": niveau}


def resumer(evaluations: list[dict], niveau: str, score: float) -> str:
    total = len(evaluations)
    ok = [e["critere"] for e in evaluations if e["statut"] == "satisfait"]
    part = [e["critere"] for e in evaluations if e["statut"] == "partiel"]
    ko = [e["critere"] for e in evaluations if e["statut"] == "non_satisfait"]
    nom = {"forte": "forte", "moyenne": "moyenne", "faible": "faible"}[niveau]
    texte = f"Correspondance {nom} ({int(score)} %) : {len(ok)} critère(s) satisfait(s) sur {total}"
    if part:
        texte += f", {len(part)} partiel(s)"
    texte += "."
    if ok:
        texte += " Points forts : " + ", ".join(ok[:5]) + "."
    if ko:
        texte += " Éléments non retrouvés dans le CV : " + ", ".join(ko[:5]) + "."
    return texte
