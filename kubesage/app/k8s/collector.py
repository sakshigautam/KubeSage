from kubernetes import client, config
from kubernetes.config.config_exception import ConfigException

def initialize_kubernetes():
  try:
    config.load_incluster_config()
  except ConfigException:
    config.load_kube_config()


initialize_kubernetes()

v1 = client.CoreV1Api()
apps = client.AppsV1Api()


def get_pods(namespace="default"):
  pods = v1.list_namespaced_pod(namespace)

  results = []

  for pod in pods.items:
    container_statuses = []


    for container in pod.status.container_statuses or []:
      waiting = container.state.waiting


      container_statuses.append({
        "name": container.name,
        "ready": container.ready,
        "restart_count": container.restart_count,
        "waiting_reason": waiting.reason if waiting else None,
        "waiting_message": waiting.message if waiting else None,

      })

      results.append({
        "name": pod.metadata.name,
        "namespace": pod.metadata.namespace,
        "phase": pod.status.phase,
        "node": pod.spec.node_name,
        "containers": container_statuses,

      })

    return results


def get_pod_logs(namespace, pod_name):
  try:
    return v1.read_namespaced_pod_log(
      name=pod_name,
      namespace=namespace,
      tail_lines=100,
      timestamps=True,
    )

  except client.ApiException as error:
    return f"Unable to retrieve logs: {error.status}"


def get_pod_events(namespace):
  events = v1.list_namespaced_event(namespace)


  return [
    {
      "reason": event.reason,
      "message": event.message,
      "object": event.involved_object.name,
      "type": event.type,

    }
    for event in events.items

  ]

