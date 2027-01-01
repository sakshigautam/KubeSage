
from pathlib import Path


RUNBOOK_DIR = Path(__file__).resolve().parents[2] / "runbooks"


def load_runbooks():
    return {
        path.stem: path.read_text(encoding="utf-8")
        for path in sorted(RUNBOOK_DIR.glob("*.md"))
        if path.stat().st_size
    }


def retrieve_runbooks(cluster_data):
    text = str(cluster_data).lower()
    runbooks = load_runbooks()

    keywords = {
        "oomkilled": ("oomkilled", "memory", "out of memory"),
        "crashloopbackoff": ("crashloopbackoff", "crash loop", "backoff"),
        "imagepullbackoff": ("imagepullbackoff", "errimagepull", "pull image"),
        "pending_pod": ("pending", "unschedulable", "no nodes", "volume"),
    }

    matches = []
    for name, terms in keywords.items():
        if name in runbooks and any(term in text for term in terms):
            matches.append(f"# {name}\n\n{runbooks[name]}")

    if matches:
        return "\n\n".join(matches)

    return "\n\n".join(
        f"# {name}\n\n{content}" for name, content in runbooks.items()
    )
