# Lab 12 Instructor Guide: Containerizing a Data Pipeline with Docker

**Duration:** 60 minutes  
**Format:** Hands-on Lab

---

## Lab Overview

Students containerize a complete data pipeline using Docker and Docker Compose. They build production-ready images, orchestrate pipeline + database services, and learn debugging techniques for containerized applications.

---

## Pre-Lab Checklist

### Requirements

- [ ] Docker Desktop installed (or Docker Engine on Linux)
- [ ] Docker Compose v2+ installed
- [ ] At least 4GB RAM available for Docker
- [ ] Terminal/command line access

### Common Setup Issues

| Issue | Solution |
|-------|----------|
| Docker not running | Start Docker Desktop |
| Permission denied | Add user to docker group (Linux) or run Docker Desktop |
| Port 5432 in use | Stop local PostgreSQL or change port mapping |
| Out of disk space | Run `docker system prune` |

---

## Time Allocation

| Part | Duration | Focus |
|------|----------|-------|
| Part 0: Setup | 5 min | Verify Docker, create structure |
| Part 1: Pipeline Code | 10 min | Create Python pipeline |
| Part 2: Dockerfile | 15 min | Write and build image |
| Part 3: Docker Compose | 15 min | Multi-container orchestration |
| Part 4: Configuration | 10 min | Environment variables |
| Part 5: Debugging | 5 min | Logs and inspection |

---

## Part-by-Part Guidance

### Part 0: Setup (5 min)

**Key Points:**
- Docker Desktop must be running
- Compose v2 is `docker compose` (no hyphen) or `docker-compose`
- Check available disk space

**If Docker Not Installed:**
- Point to [Docker Desktop](https://docs.docker.com/desktop/)
- Alternative: Use [Play with Docker](https://labs.play-with-docker.com/)

---

### Part 1: Pipeline Code (10 min)

**Key Points:**
- Standard Python pipeline structure
- Uses environment variables for configuration
- Logs pipeline progress

**Teaching Moment:**
> "Notice how we're using `os.environ.get()` everywhere. This makes the code configurable without changing code — exactly what containers need."

---

### Part 2: Dockerfile (15 min)

**Key Points:**
- Layer caching: requirements.txt BEFORE source code
- Non-root user for security
- No secrets in Dockerfile

**Critical Teaching Moment:**
When showing basic vs production Dockerfile:
> "The basic version works, but it's not production-ready. The production version adds security (non-root), observability (health check), and metadata (labels)."

**Common Mistakes:**
- Forgetting to rebuild after changes (`docker build`)
- Using `latest` tag

---

### Part 3: Docker Compose (15 min)

**Key Points:**
- Services communicate by name (`postgres:5432`)
- `depends_on` with health check ensures database is ready
- Named volumes persist data

**Teaching Moment:**
> "Notice we use `postgres` as the hostname, not `localhost`. Inside the Docker network, services reach each other by name."

**If Pipeline Fails to Connect:**
- Check health check is passing: `docker-compose ps`
- Database might not be ready despite container starting
- Use `condition: service_healthy` in depends_on

---

### Part 4: Configuration (10 min)

**Key Points:**
- Environment files separate config from code
- Different files for different environments
- Secrets still shouldn't be in files (use secrets managers in production)

**Discussion Prompt:**
> "Why do we use environment variables instead of config files inside the image?"

*Answer: So the same image can run in dev, staging, and production with different configs.*

---

### Part 5: Debugging (5 min)

**Key Points:**
- `docker-compose logs` for output
- `docker-compose exec` for interactive debugging
- `docker inspect` for container details

**Quick Debug Commands:**
```bash
docker-compose ps          # Service status
docker-compose logs -f     # Follow all logs
docker-compose exec postgres psql -U pipeline -d sales_db
```

---

## Common Student Questions

### Q: Why use slim image instead of full Python image?
**A:** Smaller (150MB vs 900MB), fewer vulnerabilities, faster to pull. Only includes what's needed.

### Q: Do I need to rebuild after changing code?
**A:** Yes! `docker-compose build` or `docker-compose up --build`. The image is immutable.

### Q: Why can't the pipeline connect to localhost:5432?
**A:** Inside the container, `localhost` refers to the container itself. Use the service name `postgres`.

### Q: What's the difference between COPY and ADD?
**A:** Use COPY for local files. ADD can download URLs and extract archives, but COPY is simpler and preferred.

### Q: How do I see what's inside the image?
**A:** `docker run -it sales-pipeline:v2 bash` opens a shell inside a new container.

---

## Assessment Criteria

| Criterion | Points | Description |
|-----------|--------|-------------|
| Dockerfile builds | 20 | Image builds without errors |
| Production patterns | 15 | Non-root user, layer caching |
| Compose orchestration | 25 | Both services start and connect |
| Data persistence | 15 | Data written to PostgreSQL |
| Environment config | 15 | Variables work correctly |
| Debugging | 10 | Can view logs and query data |

**Total: 100 points**

---

## Wrap-Up Discussion (5 minutes)

After the lab, discuss:

1. **What did Docker solve in this lab?**
   - Expected: Environment consistency, dependency isolation

2. **How did services communicate?**
   - Expected: By service name, automatic DNS in Docker network

3. **What would you need for production?**
   - Expected: Registry, CI/CD, orchestration (K8s), monitoring

---

## Connection to Course

Set expectations:

> "You've containerized a data pipeline that runs consistently anywhere. Next module covers Terraform, where you'll provision the infrastructure that RUNS these containers — servers, databases, networks."

---

## Post-Lab Notes

- Students who finish early should try stretch goals (multi-stage, pgAdmin)
- Note any Docker version compatibility issues
- Common pain point: waiting for PostgreSQL health check

---

## Resources for Instructors

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Reference](https://docs.docker.com/compose/compose-file/)
- [Play with Docker](https://labs.play-with-docker.com/) - Browser-based playground
