# Cloud File Manager — System Architecture

## 1. Overview

Cloud File Manager is a full-stack file management and sharing application built using React, FastAPI and PostgreSQL.

It supports authenticated users, folder management, file uploads, downloads and deletion.

The application supports local filesystem storage and S3-compatible object storage.

## 2. Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, JavaScript |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database migrations | Alembic |
| Authentication | JWT, Argon2 |
| Object storage | Local filesystem, S3-compatible storage |
| AWS SDK | Boto3 |
| Local AWS emulator | Floci |
| Containerization | Docker, Docker Compose |
| CI | GitHub Actions |
| Container registry | GitHub Container Registry |
| Infrastructure as Code | Terraform |
| Monitoring | Prometheus, Grafana |

## 3. Application Architecture

```mermaid
flowchart TD
    Browser[Browser]
    Frontend[React Frontend / Nginx]
    Backend[FastAPI Backend]
    Database[(PostgreSQL)]
    Storage[Storage Service]
    Local[Local Filesystem]
    S3[S3-compatible Storage / Floci]
    Prometheus[Prometheus]
    Grafana[Grafana]

    Browser --> Frontend
    Frontend --> Backend
    Backend --> Database
    Backend --> Storage
    Storage --> Local
    Storage --> S3
    Backend --> Prometheus
    Prometheus --> Grafana
```

## 4. Authentication and Authorization

- Users register and authenticate using the backend API.
- Passwords are hashed using Argon2.
- JWT tokens authenticate protected API requests.
- File and folder access is restricted to the owning user.

## 5. Storage Architecture

The storage service provides an abstraction between file APIs and storage implementations.

Supported implementations:

- Local filesystem.
- S3-compatible object storage.

The S3 implementation uses Boto3.

## 6. Infrastructure and Deployment

- Docker Compose runs the application services.
- GitHub Actions performs automated validation.
- GHCR stores backend and frontend container images.
- Terraform manages local AWS-compatible resources through Floci.

## 7. Monitoring

- Prometheus scrapes FastAPI metrics.
- Grafana visualizes application metrics.
- Docker CLI provides container health and resource information.
- Docker Compose logs provide local service logs.

## 8. Cost and Deployment Scope

The completed demonstration environment runs locally.

Floci emulates selected AWS APIs. The Terraform configuration targets the local emulator rather than actual AWS infrastructure.

No actual AWS resources are provisioned by the local demonstration setup.