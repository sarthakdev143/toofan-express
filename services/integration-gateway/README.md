# Integration Gateway Service (M9)

Abstracts all external systems behind a single internal API. Mock-first
strategy means development proceeds without waiting for real API docs.

## Endpoints

| Method | Path                                         | Description                       |
|--------|----------------------------------------------|-----------------------------------|
| GET    | /api/v1/cms/editions/{date}/stories          | Fetch stories from CMS            |
| PUT    | /api/v1/cms/stories/{id}/placement           | Reverse-sync placement to CMS     |
| GET    | /api/v1/layoutx/editions/{date}/ads          | Fetch ads from LayOutX            |

## Mock vs Real

```bash
# Use mock (default)
USE_MOCK=true

# Use real APIs (when validated)
USE_MOCK=false
CMS_API_URL=https://cms.patrika.com/api/v1
CMS_API_KEY=live-key
LAYOUTX_API_URL=https://layoutx.patrika.com/api/v1
LAYOUTX_API_KEY=live-key
```

## Transformer Layer

Only the `app/transformers/*` modules need to change when the real CMS
or LayOutX schema is validated. Everything else (clients, API, models)
stays the same.
