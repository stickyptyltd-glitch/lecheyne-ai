import os
from flask import Blueprint, Response

metrics_bp = Blueprint("metrics", __name__)

try:
    from prometheus_client import CONTENT_TYPE_LATEST, CollectorRegistry, REGISTRY, generate_latest
    from prometheus_client import multiprocess
except Exception:  # prometheus optional
    CONTENT_TYPE_LATEST = "text/plain; version=0.0.4"
    CollectorRegistry = None  # type: ignore
    REGISTRY = None  # type: ignore
    generate_latest = None  # type: ignore
    multiprocess = None  # type: ignore


@metrics_bp.get("/metrics")
def metrics():
    if generate_latest is None:
        return Response("prometheus_client not installed\n", mimetype="text/plain", status=501)

    if os.getenv("PROMETHEUS_MULTIPROC_DIR") and CollectorRegistry is not None and multiprocess is not None:
        registry = CollectorRegistry()
        multiprocess.MultiProcessCollector(registry)
    else:
        registry = REGISTRY

    data = generate_latest(registry)
    return Response(response=data, status=200, mimetype=CONTENT_TYPE_LATEST)

