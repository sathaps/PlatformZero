# PlatformZero

An open-source reference platform for modern system design: classic backend
architecture and AI serving, end to end, from laptop to cloud.

The architecture is described in [docs/architecture.md](docs/architecture.md).

## Run it

1. Copy `.env.example` to `.env` and fill in the values.
2. Create `traefik/users.htpasswd` for the Jaeger UI login.
3. `docker compose up -d --build`
