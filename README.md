# Notes App — Docker Swarm Multi-Service Stack

A multi-service application deployed on a single-node Docker Swarm cluster (Azure VM, AlmaLinux), built to practice container orchestration fundamentals: overlay networking, secrets management, stateful vs stateless service design, health checks, scaling, and rolling updates.

## Architecture

- **frontend** *(planned)* — will serve the client UI
- **api** — Python (Flask + Gunicorn) REST API, stateless, connects to Postgres and Redis
- **postgres** — PostgreSQL 18, stateful, data persisted via a bind-mounted volume with a Swarm placement constraint pinning it to a specific node
- **redis** — in-memory cache for API responses (single replica — cache consistency across multiple instances isn't handled in this project, so it's intentionally not scaled)

All services communicate over a Docker Swarm **overlay network**, using Swarm's built-in service discovery (DNS resolves service names to virtual IPs).

## Key concepts demonstrated

- **Overlay networking** — services reach each other by service name, no manual IP management
- **Docker secrets** — the Postgres password is never stored in an environment variable in plain text; it's injected via Docker secrets and read from `/run/secrets/...` inside the containers
- **Stateful service handling** — Postgres's data directory is bind-mounted to a host path, with a `deploy.placement.constraints` rule ensuring it always schedules to the node holding that data (important once a cluster has more than one node)
- **Host UID alignment** — the bind-mounted host folder's ownership is set to match the container's internal `postgres` user (UID 999) so Postgres can write to it
- **Health checks** — each service defines a `healthcheck` using its own native tooling (`pg_isready` for Postgres, `redis-cli ping` for Redis, `curl` against a `/health` endpoint for the API)
- **Restart policies** — services recover automatically from failure with a bounded retry policy (delay, window, max attempts) to avoid crash loops
- **Image layer caching** — the API's Dockerfile copies `requirements.txt` and installs dependencies *before* copying the rest of the application code, so code-only changes don't force a full dependency reinstall on rebuild

## API endpoints

| Method | Path          | Description              |
|--------|---------------|---------------------------|
| GET    | `/health`     | Health check              |
| GET    | `/notes`      | List notes (optional `?user_id=`) |
| POST   | `/notes`      | Create a note              |
| DELETE | `/notes/<id>` | Delete a note              |

## Deployment

```dockerfile
# Build the API image
cd API_app
docker build -t notes-api:1.0 .

# Create the overlay network and secret (one-time)
docker network create -d overlay my_network_swarm_project
echo -n "yourpassword" | docker secret create my_secretPSQ_project -

# Deploy the stack
docker stack deploy -c docker-compose.yml notes_project
```

## Known limitations (learning project, not production)

- Redis runs without authentication
- Postgres data directory uses a single-node bind mount, not a distributed/replicated storage solution
- No reverse proxy in front of the API yet
- Single-node Swarm cluster — placement constraints matter more once additional worker nodes are added

## Stack

Docker Swarm · PostgreSQL 18 · Redis · Python (Flask, Gunicorn) · AlmaLinux (Azure VM)
