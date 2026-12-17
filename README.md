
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