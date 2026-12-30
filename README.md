# Task List DevOps Project

## Project overview

A small task list with a browser frontend and a Python backend API. You can add tasks, and the frontend asks the backend for the task list. Tasks are kept in memory, so they reset when the backend container restarts.

## Technologies used

- Frontend: HTML, CSS, and browser JavaScript served by Nginx
- Backend: Python 3 standard library HTTP server
- Containers: Docker
- Local multi-container setup: Docker Compose
- Development machine: Linux Mint
- Planned delivery: GitHub Actions and AWS EC2

## Project structure

```text
backend/app.py          Backend API
backend/Dockerfile      Backend image instructions
frontend/index.html     Browser interface
frontend/nginx.conf     Nginx web server and API proxy settings
frontend/Dockerfile     Frontend image instructions
compose.yaml            Local frontend and backend setup
.github/workflows/      CI/CD workflow will be added later
```

## Run with Docker Compose

After Docker Engine and the Docker Compose plugin are installed, run these commands from the project folder:

```bash
docker compose up --build
```

Open <http://localhost:8080>. Add a task to check that the frontend can reach the backend. Stop the containers with `Ctrl+C`; remove the stopped containers with `docker compose down`.

Check container status in another terminal with:

```bash
docker compose ps
docker compose logs backend
```

The backend listens on port 5000 inside the Compose network. The frontend is available on port 8080 on your Linux Mint computer and proxies `/api/` requests to the backend.

## Next steps

1. Install Docker Engine and the Docker Compose plugin on Linux Mint.
2. Run the app locally and verify adding a task.
3. Create a GitHub repository and push the source.
4. Add a GitHub Actions workflow and deploy to AWS EC2 after setting up an AWS account.
