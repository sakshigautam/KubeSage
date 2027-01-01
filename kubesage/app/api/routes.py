from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from app.ai.analyzer import analyze_kubernetes_issue
from app.k8s.collector import (
    get_node_metrics,
    get_pod_events,
    get_pod_logs,
    get_pod_metrics,
    get_pods,
)
from app.rag.knowledge_base import retrieve_runbooks


router = APIRouter()


class DiagnoseRequest(BaseModel):
    namespace: str = "default"
    pod_name: str | None = None
    tail_lines: int = 100


@router.get("/health")
def health():
    return {"status": "healthy"}


@router.get("/pods")
def pods(namespace: str = "default"):
    try:
        return get_pods(namespace)
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Kubernetes API unavailable: {error}",
        ) from error


@router.get("/events")
def events(namespace: str = "default"):
    try:
        return get_pod_events(namespace)
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Kubernetes API unavailable: {error}",
        ) from error


@router.get("/metrics/pods")
def pod_metrics(namespace: str = "default"):
    try:
        return get_pod_metrics(namespace)
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Metrics API unavailable: {error}",
        ) from error


@router.get("/metrics/nodes")
def node_metrics():
    try:
        return get_node_metrics()
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Metrics API unavailable: {error}",
        ) from error


@router.get("/pods/{pod_name}/logs")
def pod_logs(
    pod_name: str,
    namespace: str = "default",
    tail_lines: int = Query(default=100, ge=1, le=10000),
):
    try:
        return {"pod": pod_name, "namespace": namespace, "logs": get_pod_logs(namespace, pod_name, tail_lines)}
    except RuntimeError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@router.post("/diagnose")
def diagnose(request: DiagnoseRequest):
    try:
        try:
            cluster_data = {
                "namespace": request.namespace,
                "pods": get_pods(request.namespace),
                "events": get_pod_events(request.namespace),
            }
        except Exception as error:
            raise HTTPException(
                status_code=503,
                detail=f"Kubernetes API unavailable: {error}",
            ) from error
        try:
            cluster_data["pod_metrics"] = get_pod_metrics(request.namespace)
        except Exception as error:
            cluster_data["pod_metrics_error"] = str(error)

        if request.pod_name:
            try:
                cluster_data["logs"] = get_pod_logs(
                    request.namespace,
                    request.pod_name,
                    request.tail_lines,
                )
            except RuntimeError as error:
                cluster_data["logs_error"] = str(error)

        runbook_context = retrieve_runbooks(cluster_data)
        return {
            "analysis": analyze_kubernetes_issue(cluster_data, runbook_context),
            "cluster_data": cluster_data,
            "runbooks_used": runbook_context,
        }
    except RuntimeError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
