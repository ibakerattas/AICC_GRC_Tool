# AICC Enterprise GRC Tool

GitHub-ready starter project for a modular Governance, Risk, Compliance, Privacy, Policy, and Third-Party Risk tool for a Saudi insurance company.

## Included Modules

- JWT Authentication
- Role-Based Access Control (RBAC)
- Risk Register
- Compliance Controls
- Control Testing
- Evidence Upload/Download
- Compliance Calendar
- Third-Party Risk Management
- Vendor Assessment
- Policy & Document Management
- Policy Attestation Campaigns
- Seed Data
- Docker Compose

## Quick Start

```bash
cp .env.example .env
docker compose up --build
```

Open:

- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Seed Data

After the containers are running:

```bash
docker compose exec backend python -m backend.seed
```

## Demo Users

| Username | Password | Role |
|---|---|---|
| admin | admin123 | admin |
| compliance | compliance123 | compliance |
| risk | risk123 | risk |
| vendor | vendor123 | tprm |
| policy | policy123 | policy |
| auditor | auditor123 | auditor |
| viewer | viewer123 | viewer |

## Upload to GitHub

```bash
git init
git add .
git commit -m "Initial enterprise GRC tool"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git push -u origin main
```

## Production Hardening Checklist

Before real production use, add:

- MFA
- LDAP/Active Directory
- HTTPS/TLS
- Alembic migrations
- Antivirus scanning for uploads
- Centralized SIEM logging
- Immutable audit logs
- Backup and restore testing
- Secure secrets management
