from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import config
from app.routers import auth, offers, candidatures, dashboard

app = FastAPI(title="Agent RH", description="Aide à l'analyse des candidatures par IA (le recruteur décide)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ORIGINES_AUTORISEES,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(offers.router)
app.include_router(candidatures.router)
app.include_router(dashboard.router)


@app.get("/health")
def health():
    return {"status": "ok"}
