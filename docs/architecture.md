# PlatformZero architecture

## Step 1: the request path

```mermaid
flowchart TD
    B[Browser / curl] -->|DNS: sslip.io| T
    subgraph VM[AWS EC2 VM - Docker]
        T[Traefik<br/>TLS termination, routing] --> U[users service<br/>FastAPI]
        T --> J[Jaeger UI]
        U --> P[(Postgres + pgvector)]
        U -. traces .-> J
        T -. traces .-> J
    end
```

- Traefik is the only container exposed to the internet (ports 80 and 443).
- Services are stateless; Postgres keeps its data in a Docker volume on the VM's EBS disk.
- OpenTelemetry inside each service sends spans to Jaeger over OTLP.
