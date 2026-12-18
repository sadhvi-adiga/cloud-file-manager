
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

## Docker Image Registry

The project uses GitHub Container Registry (GHCR) to store and distribute Docker images.

### Published images

**Backend**

```text
ghcr.io/sadhvi-adiga/cloud-file-manager-backend:latest
```

**Frontend**

```text
ghcr.io/sadhvi-adiga/cloud-file-manager-frontend:latest
```

### Pull images

```bash
docker pull ghcr.io/sadhvi-adiga/cloud-file-manager-backend:latest

docker pull ghcr.io/sadhvi-adiga/cloud-file-manager-frontend:latest
```

### Image publishing

GitHub Actions automatically builds and publishes both images when changes are pushed to the `main` branch, after the required CI validation jobs pass.

Pull Requests validate the image builds but do not publish images.

### Image tags

- `latest`: latest image published from the default branch.
- `main`: image built from the main branch.
- `sha-*`: image associated with a specific commit.

### Registry

GitHub Container Registry: https://ghcr.io

Repository: https://github.com/sadhvi-adiga/cloud-file-manager


## Object Storage — Amazon S3

The application supports two storage backends:

- Local filesystem storage
- S3-compatible object storage

The backend uses Boto3 to communicate with Amazon S3.

### Local S3 development

Floci is used as a local AWS emulator to test S3 operations without provisioning AWS resources.

The emulator runs through Docker Compose on port `4566`.

### Storage configuration

| Variable | Purpose |
|---|---|
| `STORAGE_BACKEND` | Selects `local` or `s3` |
| `S3_BUCKET_NAME` | S3 bucket name |
| `S3_REGION` | S3 region |
| `S3_ENDPOINT_URL` | Local emulator endpoint; empty for real AWS |

### Start the local S3 emulator

```bash
docker compose up -d floci
```

### Create the bucket

```bash
docker compose exec backend python -m app.scripts.create_s3_bucket
```

### Storage operations

The backend supports:

- Uploading files to S3
- Downloading files from S3
- Deleting S3 objects
- User-level file authorization
- Configurable local or S3 storage

### Security

S3 objects remain private. File access is controlled by the FastAPI backend and its authentication and authorization checks.

AWS credentials are not committed to the repository. Real AWS access is intended to use IAM roles rather than permanent credentials embedded in the application.


## Infrastructure as Code — Terraform

The project uses Terraform to define and manage infrastructure.

### Local infrastructure environment

Floci is used as a local AWS-compatible emulator. Terraform communicates with Floci through the local endpoint:

```text
http://localhost:4566
```

No real AWS resources are provisioned by this configuration.

### Terraform-managed resources

| Resource | Purpose |
|---|---|
| S3 bucket | Stores application files |
| S3 public access block | Prevents public bucket access |
| IAM role | Defines an application identity |
| IAM policy | Grants least-privilege S3 permissions |
| IAM role policy attachment | Attaches the S3 policy to the role |

### Terraform directory

```text
infra/terraform/
├── versions.tf
├── provider.tf
├── variables.tf
├── main.tf
└── outputs.tf
```

### Terraform commands

Run these commands from `infra/terraform/`:

```bash
terraform init
terraform fmt
terraform validate
terraform plan
terraform apply
terraform output
terraform state list
```

The existing S3 bucket created during local development is imported into Terraform state rather than recreated.

### Cost and deployment note

This infrastructure configuration targets local Floci. It does not provision actual AWS resources or incur AWS service charges.

Terraform state files are excluded from Git.



## Monitoring and Observability

The local deployment includes Prometheus and Grafana.

### Monitoring services

| Service | URL |
|---|---|
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

Prometheus collects FastAPI request metrics from `/metrics`.

Grafana displays the application monitoring dashboard.

Docker provides container health information, resource usage and service logs.

## Security

- Application services are bound to localhost for local development.
- Secrets are stored in ignored environment files.
- S3-compatible objects remain private.
- Backend authentication and ownership checks protect file operations.
- Nginx applies basic security response headers.

## Documentation

- [System Architecture](docs/architecture.md)
- [Deployment and Troubleshooting Runbook](docs/runbook.md)

## Local Deployment

Start all services:

```bash
docker compose up -d
```

Check service status:

```bash
docker compose ps
```

Stop services while preserving named volumes:

```bash
docker compose down
```

The project demonstration runs locally using Docker Compose and Floci. It does not provision actual AWS infrastructure or require paid AWS services.