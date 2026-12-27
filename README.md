# NexHire  Agent IA d'aide à l'analyse des candidatures RH

Offre d'emploi → Analyse IA → Import des CV → Matching → Preuves → Décision humaine.
Stack : React (Vite) · FastAPI · PostgreSQL · LangChain + FAISS (RAG) · LangGraph · Docker.

## Lancer en développement

```bash
# 1. Base de données
docker compose up -d db

# 2. Backend  (http://localhost:8000/docs)
cd backend
python -m venv venv \&\& venv\\Scripts\\activate        # Linux/Mac : source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # puis renseigner DATABASE\_URL, SECRET\_KEY (et LLM\_API\_KEY si dispo)
alembic upgrade head
uvicorn app.main:app --reload

# 3. Frontend  (http://localhost:5173)
cd ../frontend-coss
npm install
npm run dev
```

Tout lancer avec Docker : `docker compose up --build` puis ouvrir http://localhost:8080.

## Clé LLM

Dans `backend/.env` : `LLM\_API\_KEY=` (Anthropic, OpenAI, Gemini ou Groq, détecté d'après la clé ;
`LLM\_PROVIDER` / `LLM\_MODEL` / `LLM\_BASE\_URL` pour forcer). Sans clé valide, l'application
fonctionne en **mode heuristique** (extraction par règles) : un badge l'indique dans l'interface.

## Architecture

* `app/services/cv\_parser.py`, `offer\_analyzer.py` : extraction structurée (LLM, sinon règles)
* `app/services/rag.py` : découpage LangChain + index FAISS par CV, récupération des passages
* `app/services/matching\_graph.py` : workflow LangGraph `préparer → récupérer → évaluer → vérifier → noter`
* `app/services/scoring.py` : score (compétences 40 %, technologies 20 %, expérience 25 %, formation 15 %) ;
Forte ≥ 75 sans compétence obligatoire manquante, Moyenne ≥ 50, sinon Faible
* Les preuves citées par le LLM sont vérifiées dans le texte du CV ; sinon la compétence est rétrogradée et signalée.
* Jamais de décision automatique : « À examiner / À contacter / Non retenue » est saisi par le recruteur.

## Tests

```bash
cd backend \&\& pip install -r requirements-dev.txt \&\& pytest -q
```

## 🎥 Application Demo

[▶️ Watch the demo video](demo.mp4)