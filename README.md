# Notes App — Docker Swarm Project

A simple notes app, built to learn Docker Swarm. You write a note in the browser, it goes through an API, and gets saved in a database — all running as separate services on a Swarm cluster.

## What it does

1. You open the site and type a note (title + content)
2. The **frontend** sends that note to the **API**
3. The **API** saves it in **Postgres** (the database)
4. The API can also check **Redis** (a fast cache) before asking Postgres again for the same data
5. Everything is deployed as one stack on **Docker Swarm**, with health checks and automatic restarts if something crashes

## Architecture

```mermaid
flowchart LR
    User((You, in a browser))

    subgraph Swarm["Docker Swarm — overlay network"]
        FE[frontend<br/>nginx]
        API[api<br/>Flask + Gunicorn]
        DB[(postgres<br/>stores notes)]
        Cache[(redis<br/>cache)]
    end

    User -->|open page| FE
    FE -->|POST /notes, GET /notes| API
    API -->|save / read notes| DB
    API -->|check cache first| Cache
```

**In plain words:** the browser only ever talks to the frontend. The frontend asks the API to do things. The API is the only service that talks to the database and the cache — nothing else touches them directly.

## The services

| Service    | What it's for                                  | Notes |
|------------|--------------------------------------------------|-------|
| `frontend` | The web page you see                            | nginx serving a single HTML page |
| `api`      | Handles requests, talks to the database          | Python (Flask), stateless — can scale to multiple copies |
| `postgres` | Stores the actual notes                          | Stateful — data lives in a folder on the server, pinned to one machine |
| `redis`    | Fast, temporary cache                             | Stateless from a data standpoint — okay to lose on restart |

## Why some services need extra care and others don't

- `postgres` holds real data, so it's tied to one server and gets a persistent folder — losing this would lose everyone's notes.
- `redis` is just a cache, so it's fine if it resets — nothing important is lost, it just re-fetches from postgres next time.
- `api` and `frontend` don't store anything themselves, so they can be replaced or restarted freely, and could run as multiple copies for reliability.

## How to run it

```bash
# one-time setup
docker network create -d overlay my_network_swarm_project
echo -n "yourpassword" | docker secret create my_secretPSQ_project -

# build the images
cd API_app && docker build -t notes-api:1.0 . && cd ..
cd frontend && docker build -t notes-frontend:1.0 . && cd ..

# deploy the whole stack
docker stack deploy -c docker-compose.yml notes_project

# check it's running
docker service ls
```

## What I learned building this

- How services find each other on a Swarm overlay network (by name, through Docker's built-in DNS)
- How to keep secrets (like a database password) out of plain-text config, using Docker secrets
- The difference between a stateful service (needs a persistent volume, pinned to one node) and a stateless one (safe to scale, safe to restart anywhere)
- Health checks and restart policies, so the stack recovers from failures on its own
- Why `docker stack deploy` needs a pre-built image instead of building on the fly, unlike plain `docker-compose up`

## Known limitations (this is a learning project, not production)

- Redis has no password
- Postgres runs on a single node with a local folder, not a distributed storage system
- Only one manager node — placement constraints matter more once there's more than one machine

---

Built on Docker Swarm · PostgreSQL · Redis · Python (Flask) · nginx · AlmaLinux (Azure VM)
