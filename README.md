
# Cloud File Manager

A cloud-based file management and sharing application.

## Technology Stack

### Development
- Python
- FastAPI
- React
- PostgreSQL

### DevOps
- Git
- Docker
- Docker Compose
- GitHub Actions
- GitHub Container Registry

### Cloud & Infrastructure
- AWS EC2
- AWS S3
- AWS RDS
- AWS ECR
- IAM
- CloudWatch
- Terraform
- Floci (Local AWS Emulator)

## Project Goals

- Develop secure REST APIs.
- Implement user authentication and authorization.
- Upload, download, organize and share files.
- Containerize the application.
- Implement automated CI/CD pipelines.
- Deploy the application to AWS.
- Provision infrastructure using Terraform.


## Running the Application with Docker

### Prerequisites
- Docker Desktop
- Docker Compose

### Configuration

Create a root `.env` file with the required database and JWT settings.

### Start the application

```bash
docker compose up --build -d
```

### Access the application

| Component | URL |
|---|---|
| Frontend | http://localhost:8080 |
| Backend API | http://localhost:8000 |
| API documentation | http://localhost:8000/docs |

### View logs

```bash
docker compose logs -f
```

### Stop the application

```bash
docker compose down
```

Docker named volumes preserve PostgreSQL data and uploaded files when containers are stopped and removed. Avoid `docker compose down -v` unless you intentionally want to delete that persistent data.

## Continuous Integration

The project uses GitHub Actions for automated Continuous Integration.

The CI workflow is triggered by:
- Pushes to the `main` branch
- Pull Requests targeting `main`
- Manual workflow execution

### Automated checks

| Job | Validation |
|---|---|
| Backend Tests | Python dependency installation, compilation and pytest |
| Frontend Build | npm dependency installation and React production build |
| Docker Image Build | Backend and frontend Docker image builds |
| Compose Validation | Docker Compose configuration validation |

### Workflow location

`.github/workflows/ci.yaml`

The CI workflow validates changes but does not publish container images or deploy the application.