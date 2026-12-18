# Cloud File Manager — Deployment and Troubleshooting Runbook

## 1. Prerequisites

- Docker Desktop
- Docker Compose
- Git

## 2. Start the application

From the project root:

```bash
docker compose up -d
```

## 3. Check service status

```bash
docker compose ps
```

## 4. Application URLs

| Service | URL |
|---|---|
| Frontend | http://localhost:8080 |
| Backend health | http://localhost:8000/health |
| Backend API documentation | http://localhost:8000/docs |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |
| Floci | http://localhost:4566 |

## 5. View logs

```bash
docker compose logs -f
```

Backend only:

```bash
docker compose logs -f backend
```

## 6. Restart a service

```bash
docker compose restart backend
```

## 7. Stop the application

```bash
docker compose down
```

Named volumes are retained.

Do not use `docker compose down -v` unless intentionally deleting all persistent application and monitoring data.

## 8. Common problems

### Backend is unhealthy

```bash
docker compose logs backend
```

Check environment variables, database connectivity and application startup errors.

### Prometheus target is DOWN

Check:

- Backend container status.
- Backend `/metrics` endpoint.
- Prometheus target address.
- Docker Compose network connectivity.

### Grafana shows no data

Check:

- Prometheus target health.
- Grafana Prometheus data source.
- Dashboard query metric names.
- Whether API traffic has been generated.

### S3 operations fail

Check:

- Floci container status.
- S3 bucket existence.
- Backend S3 endpoint configuration.
- Backend logs.

### Database connection fails

```bash
docker compose logs postgres
```

Verify PostgreSQL health and the backend database URL.

## 9. Resource monitoring

```bash
docker stats
```

## 10. Terraform checks

From `infra/terraform/`:

```bash
terraform fmt -check
terraform validate
terraform plan
```

The configured provider targets local Floci.

Do not change the provider to a real AWS endpoint for the local demonstration.

## 11. Backup warning

Database data, uploaded objects and monitoring data are stored in Docker volumes.

Before deleting or resetting volumes, make a backup of any data that must be retained.