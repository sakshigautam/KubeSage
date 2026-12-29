from fastapi import FastAPI
from app.k8s.collector import (
  get_pods,
  get_pod_events,
)

app = FastAPI(
  title="KubeSage",
  description="AI Kuberneres Troubleshooting Assistant",
  version="1.0.0",
)

@app.get("/")
def home():
  return {
    "message": "Welcome to KubeSage"
  }


@app.get("/pods")
def pods(namespace: str = "default"):
  return get_pods(namespace)


@app.get("/events")
def events(namespace: str = "default"):
  return get_pod_events(namespace)


@app.get("/health")
def health():
  return {"status": "healthy"}
