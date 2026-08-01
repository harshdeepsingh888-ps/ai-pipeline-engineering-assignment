# Production Secrets Management & Security Protocol

## 1. Overview
This document details the production secrets strategy, environment variable hygiene, GitHub Secrets configuration, and secret rotation SOP for the `ai-pipeline-engineering-assignment` repository.

---

## 2. Zero Hardcoding Policy
* **Strict Enforcement**: No API keys, passwords, bearer tokens, or private endpoints may ever be committed to git history.
* **Automated Guardrails**: `ruff` and GitHub Actions static analysis check for accidental string token patterns on every commit.

---

## 3. Environment Variable Architecture
The application uses `pydantic-settings` (`app/config.py`) to parse and validate environment variables at startup.

| Secret / Config Variable | Source | Production Store | Description |
| :--- | :--- | :--- | :--- |
| `OPENAI_API_KEY` | Environment / `.env` | GitHub Secrets / AWS Secrets Manager | API key for live LLM providers. |
| `APP_ENV` | Environment / `.env` | CI/CD Environment Variable | Set to `production` or `staging`. |
| `FAULT_RATE` | Environment / `.env` | Helm Chart / Container Env | Set to `0.0` in production. |

---

## 4. GitHub Secrets Setup
When deploying via GitHub Actions, store production secrets under **Settings > Secrets and variables > Actions**:

* `OPENAI_API_KEY`: Enterprise API key for production inference.
* `STAGING_DEPLOY_WEBHOOK`: Secure webhook URL for deployment hooks.
* `SLACK_ALERT_WEBHOOK`: Incident notification webhook for post-deployment health alerts.

---

## 5. Secret Rotation Standard Operating Procedure (SOP)
Secrets must be rotated **every 90 days** or immediately upon employee offboarding / suspected leakage.

### Emergency 5-Step Secret Rotation:
1. **Generate New Key**: Create a new API key in the provider console (OpenAI / AWS / Vault).
2. **Update Staging/Production Vault**: Update `OPENAI_API_KEY` in GitHub Secrets and AWS Secrets Manager.
3. **Trigger Zero-Downtime Reload**: Execute a rolling restart of the API container cluster (`kubectl rollout restart deployment/ai-pipeline`).
4. **Verify Health**: Monitor `/health` and request logs to confirm API authorization passes.
5. **Revoke Old Key**: Revoke the deprecated API key in the provider console.
