# Toofan Express - Operations Runbook

## On-Call Procedures

### 4 AM Deadline Rush

The production deadline is 4 AM IST. The critical window is 2 AM - 4 AM.

**If solver_runtime_ms > 5000 for more than 3 pages in 5 min:**
1. Check `toofan_solver_runtime_ms_observed` in Grafana
2. Scale layout-engine: `kubectl scale deploy/layout-engine --replicas=20 -n toofan-express`
3. If still slow, manually trigger fallback heuristic via `/api/v1/layout/solve?force_fallback=true`

**If hotfolder delivery fails:**
1. Check `toofan_hotfolder_deliveries_total{status="failed"}` in Grafana
2. Verify SMB mount: `kubectl exec deploy/routing -- ls -la /mnt/ctp/hotfolder`
3. If mount is stale: `kubectl rollout restart deploy/routing -n toofan-express`
4. Manually copy stuck PDFs: `kubectl cp pod:/tmp/exports /tmp/manual-copy`

**If preflight keeps failing:**
1. Check `toofan_preflight_failures_total` by check name
2. Most common cause: image DPI < 300
3. Re-export at higher DPI via `/api/v1/export/pages/{id}/pdf?force=true`
4. If still failing, escalate to press operator (Phone: +91-XXXX-XXXX)

### Shadow Mode (Weeks 5-6)

Shadow Mode = AI-generated layouts run in parallel with manual Quark workflow.

**Daily comparison checklist:**
- [ ] Compare AI layout vs manual layout for Page 1
- [ ] Log discrepancies in `docs/shadow-mode-log.md`
- [ ] Verify all ads are placed correctly
- [ ] Verify no story overlaps
- [ ] Verify fonts are embedded
- [ ] Print a sample and compare colors

**Promotion criteria (Shadow -> Production):**
- 5 consecutive days with zero critical discrepancies
- Press operator sign-off on calibration tests (PPSS section 11)
- Editorial team UAT pass rate >= 90%

### Disaster Recovery

**Database failure:**
- RDS Multi-AZ fails over automatically (RTO: 60s, RPO: 5 min)
- Verify: `kubectl exec deploy/admin -- alembic current`
- If failover didn't happen: `aws rds failover-db-cluster --db-cluster-identifier toofan-postgres`

**Kafka failure:**
- Services fall back to in-process event bus (degraded mode)
- Logs continue to work; events are processed sequentially per service
- Recovery: services auto-reconnect when Kafka is healthy

**Complete region failure:**
- RPO: 5 min (RDS PITR)
- RTO: 4 hours (Terraform apply + restore)
- Runbook: `docs/dr-full-region.md`
