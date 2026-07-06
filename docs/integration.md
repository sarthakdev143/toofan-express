# Toofan Express - Integration Guide

## External Systems

### 1. Patrika CMS

**Purpose:** Source of truth for stories, images, and editorial metadata.

**Integration Mode:** Mock-First via Integration Gateway (M9)

| Environment | USE_MOCK | Endpoint                                  |
|-------------|----------|-------------------------------------------|
| Dev         | true     | http://localhost:8009/api/v1/cms/*        |
| Staging     | true     | https://staging.toofan.patrika.com/...    |
| Production  | false    | https://cms.patrika.com/api/v1            |

**Authentication:** `X-API-Key` header (stored in K8s Secret `toofan-secrets`).

### 2. LayOutX Ad Software

**Purpose:** Source of truth for ad bookings, dimensions, and fixed placements.

| Environment | Endpoint                                  |
|-------------|-------------------------------------------|
| Dev         | http://localhost:8009/api/v1/layoutx/*    |
| Production  | https://layoutx.patrika.com/api/v1        |

### 3. GMG / CTP Hotfolder

**Purpose:** Print-ready PDF delivery.

| Environment | Protocol | Path                       |
|-------------|----------|----------------------------|
| Dev         | local    | /tmp/toofan/hotfolder      |
| Production  | SMB      | /mnt/ctp/hotfolder         |

## Switching from Mock to Real (1-Day Procedure)

1. Patrika IT validates the API contract (`docs/api-contract.md`)
2. Update `app/transformers/cms.py` field mappings (if names differ)
3. Update `app/transformers/layoutx.py` field mappings (if names differ)
4. Set `USE_MOCK=false` in `infra/k8s/configmap.yaml`
5. Add `CMS_API_KEY` and `LAYOUTX_API_KEY` to K8s Secret
6. Deploy: `kubectl rollout restart deploy/integration-gateway -n toofan-express`
7. Smoke test: `make smoke-test`
8. Verify on staging for 24h before promoting to production

## Reverse Sync (Editorial -> CMS)

When an editor finalises a page in the Page Editor (M4):

1. M4 emits `toofan.page.finalised` event
2. Sync Agent (M10) picks up the event
3. Sync Agent calls Integration Gateway PUT `/api/v1/cms/stories/{id}/placement` for each story on the page
4. Integration Gateway transforms the internal placement to CMS schema and calls the real API
5. CMS now has the final page coordinates for every story

This closes the data drift loop - the CMS always reflects what was actually printed.
