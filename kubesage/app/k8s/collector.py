from kubernetes import client, config
from kubernetes.config.config_exception import ConfigException


_v1 = None
_custom = None


def _get_clients():
    global _v1, _custom
    if _v1 is not None and _custom is not None:
        return _v1, _custom

    try:
        try:
            config.load_incluster_config()
        except ConfigException:
            config.load_kube_config()
    except ConfigException as error:
        raise RuntimeError(
            "Kubernetes configuration is unavailable. "
            "Configure kubectl or run the API in a Kubernetes pod."
        ) from error

    _v1 = client.CoreV1Api()
    _custom = client.CustomObjectsApi()
    return _v1, _custom


def get_pods(namespace="default"):
    v1, _ = _get_clients()
    pods = v1.list_namespaced_pod(namespace)
    results = []

    for pod in pods.items:
        container_statuses = []
        for container in pod.status.container_statuses or []:
            waiting = container.state.waiting
            terminated = container.state.terminated
            container_statuses.append({
                "name": container.name,
                "ready": container.ready,
                "restart_count": container.restart_count,
                "waiting_reason": waiting.reason if waiting else None,
                "waiting_message": waiting.message if waiting else None,
                "terminated_reason": terminated.reason if terminated else None,
                "terminated_exit_code": terminated.exit_code if terminated else None,
            })

        results.append({
            "name": pod.metadata.name,
            "namespace": pod.metadata.namespace,
            "phase": pod.status.phase,
            "node": pod.spec.node_name,
            "conditions": [
                {
                    "type": condition.type,
                    "status": condition.status,
                    "reason": condition.reason,
                    "message": condition.message,
                }
                for condition in pod.status.conditions or []
            ],
            "containers": container_statuses,
        })

    return results


def get_pod_logs(namespace, pod_name, tail_lines=100):
    v1, _ = _get_clients()
    try:
        return v1.read_namespaced_pod_log(
            name=pod_name,
            namespace=namespace,
            tail_lines=tail_lines,
            timestamps=True,
        )
    except client.ApiException as error:
        raise RuntimeError(
            f"Unable to retrieve logs for pod {pod_name}: "
            f"Kubernetes API returned status {error.status}"
        ) from error


def get_pod_events(namespace):
    v1, _ = _get_clients()
    events = v1.list_namespaced_event(namespace)
    return [
        {
            "timestamp": event.last_timestamp or event.event_time or event.metadata.creation_timestamp,
            "reason": event.reason,
            "message": event.message,
            "object": event.involved_object.name,
            "object_kind": event.involved_object.kind,
            "type": event.type,
            "count": event.count,
        }
        for event in events.items
    ]


def get_pod_metrics(namespace):
    _, custom = _get_clients()
    metrics = custom.list_namespaced_custom_object(
        group="metrics.k8s.io",
        version="v1beta1",
        namespace=namespace,
        plural="pods",
    )
    return [
        {
            "name": pod["metadata"]["name"],
            "namespace": pod["metadata"]["namespace"],
            "containers": [
                {
                    "name": container["name"],
                    "cpu": container["usage"]["cpu"],
                    "memory": container["usage"]["memory"],
                }
                for container in pod["containers"]
            ],
            "timestamp": pod["timestamp"],
            "window": pod["window"],
        }
        for pod in metrics["items"]
    ]


def get_node_metrics():
    _, custom = _get_clients()
    metrics = custom.list_cluster_custom_object(
        group="metrics.k8s.io",
        version="v1beta1",
        plural="nodes",
    )
    return [
        {
            "name": node["metadata"]["name"],
            "cpu": node["usage"]["cpu"],
            "memory": node["usage"]["memory"],
            "timestamp": node["timestamp"],
            "window": node["window"],
        }
        for node in metrics["items"]
    ]

