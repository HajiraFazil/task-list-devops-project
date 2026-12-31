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
.github/workflows/ci.yml  GitHub Actions image build and EC2 deployment workflow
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

## Progress against the project guidelines

| Area | Current state |
| --- | --- |
| Application | Complete; local and EC2 browser checks confirmed task creation and API access. |
| Docker | Complete; both images and containers ran locally and on EC2. |
| Source control | The project is in the GitHub repository. |
| GitHub Actions | Workflow builds both images for pushes and pull requests targeting `main`; pushes to `main` deploy through Systems Manager after the build succeeds. |
| Local verification | Complete; Compose health check returned `200 OK`, and adding tasks worked in the browser. |
| AWS deployment | Manual deployment complete; app is available at the EC2 public IPv4 address on port 8080. |
| Deployment automation | Workflow uses GitHub OIDC and Systems Manager; AWS IAM roles, GitHub repository settings, and a successful deployment run are still needed. |
| Delivery evidence | Still to do: capture a successful Actions run, the live app, running EC2 containers, and a push-to-deployment demonstration. |

## Next steps

1. Attach an EC2 instance role with `AmazonSSMManagedInstanceCore` and configure a GitHub OIDC role scoped to this repository's `main` branch and this EC2 instance.
2. Add GitHub repository secrets `AWS_ROLE_TO_ASSUME`, `AWS_REGION`, and `EC2_INSTANCE_ID`. Do not store long-lived AWS access keys or the EC2 SSH key in GitHub for this workflow.
3. Push this feature branch and open a pull request to `main`; confirm the image build succeeds before merging.
4. After merging, confirm the `main` push runs the Systems Manager deployment job. Verify the live app, run `docker ps` on EC2, and save the workflow and deployment evidence for submission.
