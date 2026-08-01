# Production Incident Response & Rollback Playbook

## 1. Executive Summary
This playbook defines the exact procedure to execute during the **First 5 Minutes** of an active production incident (e.g. latency spike, high error rates, unhandled exception surges, or quality drop).

---

## 2. First 5 Minutes Incident Response Timeline

```
[Minute 0] PagerAlert Triggers / SRE On-Call Acknowledges
    │
[Minute 1] Pause Deployment Pipelines (Freeze GitHub Actions merge hooks)
    │
[Minute 2] Execute Instant Rollback to Last Known Good Tag (v1.0.0-previous)
    │
[Minute 3] Verify Service Health via GET /health & Synthetic Probe
    │
[Minute 4] Filter Structured Logs by Correlation ID (request_id)
    │
[Minute 5] Post Incident Status Update & Initiate Root Cause Analysis (RCA)
```

---

## 3. Detailed Step-by-Step Execution

### Step 1: Pause Deployments (Minute 1)
Disable GitHub Actions deployments immediately to prevent broken code from propagating to additional pods:
```bash
gh workflow disable "CI/CD Pipeline"
```

### Step 2: Rollback Deployment (Minute 2)
Revert the production container tag or execute git revert:
```bash
# Docker / Kubernetes Rollback
kubectl rollout undo deployment/ai-pipeline-app -n production

# Git Revert Fallback
git revert HEAD -m "Reverting broken release commit"
git push origin main
```

### Step 3: Verify Health (Minute 3)
Check container health probes and verify endpoint status:
```bash
curl -f http://api.production.internal:8000/health
```
Expected output:
```json
{"status": "healthy", "app_env": "production", "model": "gpt-4o"}
```

### Step 4: Inspect Structured Logs (Minute 4)
Filter production logs by `request_id`, `stage`, `error`, and `duration_ms`:
```bash
# Query JSON log stream for error traces
cat /var/log/ai-pipeline/app.log | jq 'select(.level=="ERROR" or .duration_ms > 10000)'
```

### Step 5: Service Recovery & Post-Mortem (Minute 5+)
1. Verify error rate returns to `< 0.01%`.
2. Re-enable deployment pipeline once hotfix PR passes all tests and review.
3. Conduct blameless Post-Mortem using standard RCA template (Timeline, Root Cause, Remediation Actions).
