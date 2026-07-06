# Routing & Hotfolder Service (M6)

Delivers finalised PDFs to the CTP/GMG press hotfolder via SMB/NFS, with
retry + exponential backoff. Also publishes to digital channels.

## Endpoints

| Method | Path                       | Description                          |
|--------|----------------------------|--------------------------------------|
| POST   | /api/v1/delivery/hotfolder | Copy PDF to press hotfolder          |
| POST   | /api/v1/digital/publish    | Publish to website/e-paper/social    |

## File Naming Convention

`{EditionName}_{Date}_{PageNumber}.pdf` e.g. `Delhi_2026-07-30_P1.pdf`

## Retry Strategy

3 attempts with exponential backoff (1s, 2s, 4s). If all fail, the
`AGENT_FALLBACK` event is emitted so the Fallback Agent can alert the
press operator.
