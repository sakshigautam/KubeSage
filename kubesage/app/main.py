from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(
    title="KubeSage",
    description="AI Kubernetes Troubleshooting Assistant",
    version="1.0.0",
)


@app.get("/")
def home():
    return {
        "message": "Welcome to KubeSage",
        "docs": "/docs",
        "diagnose": "/diagnose",
    }


app.include_router(router)
