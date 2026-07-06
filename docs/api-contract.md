# Toofan Express — API Integration Contract

External system integration specification (Assumed Schema v1.0).

## 1. Patrika CMS API

**Authentication:** `X-API-Key` header
**Base URL (assumed):** `https://cms.patrika.com/api/v1`

### Endpoints

| Method | Path                                | Purpose                                |
|--------|-------------------------------------|----------------------------------------|
| GET    | `/editions/{date}/stories`          | Fetch stories for an edition           |
| PUT    | `/stories/{id}/placement`           | Reverse-sync final page coordinates    |

## 2. LayOutX Ad API

**Authentication:** `X-API-Key` header
**Base URL (assumed):** `https://layoutx.patrika.com/api/v1`

### Endpoints

| Method | Path                                | Purpose                                |
|--------|-------------------------------------|----------------------------------------|
| GET    | `/editions/{date}/ads`              | Fetch confirmed ad placements          |

## 3. Mock-First Strategy

Until Patrika IT validates this contract, Toofan Express runs against a
built-in mock server that conforms to the assumed schemas. Toggle with
`USE_MOCK=True/False`. Switching to real APIs requires only transformer
updates — a 1-day effort.

See `docs/integration.md` for the full transformer mapping table.
