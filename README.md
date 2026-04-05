# SRE Dashboard PoC

PoC completa de observabilidad SRE para un servicio de pagos simulado, construida con FastAPI, Prometheus y Grafana. El objetivo es visualizar SLOs, error budget y burn rate alerts de forma inmediata en un entorno local con Docker Desktop.

## Arquitectura

```text
                +------------------------+
                |       Grafana          |
                |  Dashboards + SLOs     |
                |        :3000           |
                +-----------^------------+
                            |
                            | queries
                            |
                +-----------+------------+
                |      Prometheus        |
                | scrape + alert rules   |
                |        :9090           |
                +-----------^------------+
                            |
                            | /metrics
                            |
        +-------------------+-------------------+
        |          FastAPI Payment API          |
        |  /pay /health /metrics (manual metrics)|
        |                 :8000                 |
        +-------------------^-------------------+
                            |
                            | POST /pay loop
                            |
                +-----------+------------+
                |        Loadgen         |
                | alpine/curl            |
                +------------------------+
```

## SLOs Definidos

| SLO | Objetivo | Ventana | Error Budget |
|---|---|---|---|
| Disponibilidad | 99.9% requests exitosas | 30 días | 0.1% |
| Latencia | p99 < 300ms | 30 días | 1% |

## Quickstart (3 comandos)

```bash
git clone https://github.com/adelriob/sre-dashboard-poc.git
cd sre-dashboard-poc
docker compose up --build -d
```

Luego abre en el navegador:

- Grafana: http://localhost:3000
- Prometheus: http://localhost:9090
- API: http://localhost:8000

## Qué Ver En El Dashboard

- Fila SLO Status:
  - Disponibilidad actual (proxy 30m)
  - Error budget restante
  - Burn rate (1h y 6h)
- Fila Latencia:
  - p50, p95, p99
  - objetivo visual en 300ms
  - request rate (RPS)
- Fila Errores:
  - error rate por status code
  - total de requests en el rango seleccionado

Refresh del dashboard: 10s.
Rango por defecto: últimos 15 minutos.

## Detener Servicios

```bash
docker compose down
```

## Stack Tecnológico

- FastAPI + Uvicorn
- Prometheus
- Grafana
- Docker Compose
- prometheus-client (instrumentación manual)

## Licencia

MIT