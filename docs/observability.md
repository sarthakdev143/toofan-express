# Toofan Express - Observability

## Metrics (Prometheus + Grafana)

All services expose `/metrics` in Prometheus format. Key dashboards:

| Dashboard | Panels                                            |
|-----------|---------------------------------------------------|
| Overview  | Editions in progress, pages by status, errors     |
| Solver    | Runtime histogram, fallback rate, infeasible rate |
| Preflight | Failure count by check, warning count             |
| Hotfolder | Delivery count, retry count, failure rate         |
| Pipeline  | Event throughput per topic, end-to-end latency    |

## Logs (ELK)

Structured JSON logs shipped via Filebeat to Elasticsearch.

Key fields for filtering:
- `service` - service name (content-intake, layout-engine, etc.)
- `trace_id` - correlates logs across services for one user request
- `level` - INFO / WARNING / ERROR
- `event` - dotted event name (e.g., `story.submitted`)

## Tracing (Jaeger)

OpenTelemetry instrumentation on all services. Sample rate: 10% in production,
100% in staging.

## Alerting Rules

See `services/monitoring/app/api/alerts.py` for the rule definitions. All
alerts route to Slack `#toofan-alerts`. Critical alerts also page PagerDuty.

## SLOs

| Service             | SLO                                | Target  |
|---------------------|------------------------------------|---------|
| content-intake      | Story create latency (P95)        | < 200ms |
| editorial-palette   | List stories latency (P95)        | < 500ms |
| layout-engine       | Solver runtime (P95)              | < 5s    |
| page-editor         | Component update latency (P95)    | < 100ms |
| pdf-export          | PDF generation (P95)              | < 30s   |
| routing             | Hotfolder delivery (P95)          | < 5s    |
| Overall             | Page finalised -> Hotfolder SLA   | < 10min |
