# Prometheus Scrape Configuration (Example)

This example shows how to scrape metrics from the app `/metrics` endpoint.

## Single host
```
scrape_configs:
  - job_name: 'domain-reseller'
    scrape_interval: 15s
    static_configs:
      - targets: ['localhost:8000']
    metrics_path: /metrics
```

## Docker Compose target
- If Prometheus runs on the same docker network, use the service name:
```
  - job_name: 'domain-reseller-compose'
    scrape_interval: 15s
    static_configs:
      - targets: ['app:8000']
    metrics_path: /metrics
```

## Blackbox exporter (readiness probes)
- Start blackbox (Compose): `docker compose -f docker-compose.yml --profile monitoring up -d blackbox`
- Scrape config:
```
  - job_name: 'readyz'
    metrics_path: /probe
    params:
      module: [http_2xx]
    static_configs:
      - targets:
        - http://app:8000/readyz
    relabel_configs:
      - source_labels: [__address__]
        target_label: __param_target
      - target_label: __address__
        replacement: blackbox:9115
      - source_labels: [__param_target]
        target_label: instance
```

## Multiprocess (Gunicorn)
- Set `PROMETHEUS_MULTIPROC_DIR=/tmp/prom_metrics`
- Ensure the directory exists and is writable; the entrypoint creates and cleans it on startup
- The `/metrics` endpoint automatically switches to multiprocess mode when the env var is set

Notes
- Keep label cardinality low: metrics aggregate on `method`, `endpoint`, `status`
- Secure metrics with network policies or a reverse proxy if needed
