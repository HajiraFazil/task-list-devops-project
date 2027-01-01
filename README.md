# Task List DevOps Project

## Project overview

This project is a small full-stack task list. A browser page lets you add and delete tasks. It sends API requests through Nginx to a Python backend. Tasks are kept in memory, so they remain while the backend is running but reset if that container restarts.

## Technologies

- Frontend: HTML, CSS, and browser JavaScript
- Web server and API proxy: Nginx
- Backend API: Python 3.12 standard library HTTP server
- Containers: Docker
- Local multi-container setup: Docker Compose
- CI/CD: GitHub Actions
- AWS deployment: EC2, IAM OIDC, and Systems Manager Run Command
- Development environment: Linux

## Project structure

```text
backend/app.py                 Python task API
backend/test_app.py            API unit and HTTP tests
backend/Dockerfile             Backend image instructions
frontend/index.html             Task list page and browser API calls
frontend/nginx.conf             Nginx static site and API proxy config
frontend/Dockerfile             Frontend image instructions
compose.yaml                    Local frontend and backend services
.github/workflows/ci.yml        Docker build and EC2 deployment workflow
```

The project guideline PDF is a local handout and is excluded from Git by `.gitignore`.

## Run locally

### Requirements

- Docker Engine and the Docker Compose plugin
- Python 3.12 or newer to run the API tests
- `curl` for command-line API checks

### Run the API tests

From the project folder, run:

```bash
python3 -m unittest discover -s backend -p 'test_*.py' -v
```

### Start the application

```bash
docker compose up --build -d
```

Open <http://localhost:8080>. Add a task, then press its **Delete** button to remove it. The frontend calls the backend through Nginx, so the browser only needs the frontend address.

You can also check the API through the frontend proxy:

```bash
curl -i http://localhost:8080/api/health
curl -i http://localhost:8080/api/tasks
curl -i -X POST http://localhost:8080/api/tasks \
  -H 'Content-Type: application/json' \
  -d '{"title":"Try the task API"}'
```

The POST response contains the new task ID. Use that ID to delete the task:

```bash
curl -i -X DELETE http://localhost:8080/api/tasks/1
```

Replace `1` with the ID returned by the POST request. The API also returns `400` for an invalid task ID and `404` when the task does not exist.

Check the containers and logs with:

```bash
docker compose ps
docker compose logs --tail=100 backend frontend
```

Stop and remove the local containers with:

```bash
docker compose down
```

The backend listens on port `5000` inside the Compose network. Compose publishes only the frontend on host port `8080`; the frontend proxies `/api/` requests to the backend service.

## AWS and GitHub Actions deployment

The workflow is in `.github/workflows/ci.yml`.

- Pull requests targeting `main` run the backend API tests and build both Docker images.
- Pushes to `main` run the backend API tests and build both images, authenticate to AWS with GitHub OIDC, then send an SSM Run Command to the EC2 instance. The instance pulls `main` and runs `docker compose up --build -d`.
- The frontend is published on EC2 port `8080`. The backend port `5000` is not published to the internet.

The workflow reads these GitHub repository secrets. Their values are not stored in this repository:

| Secret | Purpose |
| --- | --- |
| `AWS_ROLE_TO_ASSUME` | IAM role ARN trusted by GitHub OIDC |
| `AWS_REGION` | AWS region for the EC2 instance |
| `EC2_INSTANCE_ID` | EC2 instance targeted by Systems Manager |

For deployment, the AWS account must have the GitHub OIDC provider and an IAM role whose trust policy allows this repository's `main` branch. The role needs SSM permissions for the target EC2 instance and `AWS-RunShellScript`. The EC2 instance needs an instance role with `AmazonSSMManagedInstanceCore` and must appear as a managed node in Systems Manager.

To deploy an application change, push it to a feature branch, open a pull request to `main`, and check that the image build passes. After the pull request is merged, the push to `main` triggers the deployment job. Do not commit AWS credentials, access keys, or SSH private keys.

The current public app URL is <http://13.232.226.27:8080>.

## Verification status

The project owner reports that the deployed page loads, adding tasks works, and tasks remain visible after a browser refresh. The latest recorded main-branch workflow run [53118498095](https://github.com/HajiraFazil/task-list-devops-project/actions/runs/53118498095) passed the Docker build and SSM deployment; its output showed both containers running.

The Delete API, frontend button, and tests in this feature branch are not deployed until the branch is reviewed and merged. After deployment, verify the Delete button in the browser and confirm the API behavior with the commands above.

## Project guideline checklist

| Requirement | Current status |
| --- | --- |
| Full-stack application with frontend-to-backend API calls | Existing Add flow works; Delete is implemented on this feature branch and needs deployment verification. |
| Frontend and backend Dockerfiles | Present. |
| Docker Compose setup and run instructions | Present; see the local setup commands above. |
| GitHub Actions builds both Docker images | Configured for pull requests and pushes to `main`. |
| GitHub Actions deploys to EC2 | OIDC and SSM deployment succeeded in run 53118498095. |
| Public EC2 application | Owner reports the page loads at the URL above; confirm the Delete feature after it is deployed. |
| Code-push-to-deployment demonstration | The deployment workflow has succeeded; still capture a run showing an application code change (including Delete) deployed. |
| Submission evidence | Still needed: successful Actions run, live app screenshot, EC2 `docker ps` screenshot, and a short push-to-deployment demonstration in the format requested by the instructor. |
