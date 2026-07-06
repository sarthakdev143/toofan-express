# PDF & Quark Export Service (M5)

Generates print-ready PDF/X-1a:2003 files and Quark-compatible XML.

## Endpoints

| Method | Path                              | Description              |
|--------|-----------------------------------|--------------------------|
| POST   | /api/v1/export/pages/{id}/pdf     | Generate print-ready PDF |
| POST   | /api/v1/export/pages/{id}/quark   | Generate Quark XML       |
| POST   | /api/v1/preflight/pages/{id}      | Run preflight checks     |

## Preflight Checks (hardcoded from PPSS)

- PDF standard: PDF/X-1a:2003
- Trim size: 580 x 380 mm
- Bleed: 3mm all sides
- Color: CMYK only (no RGB)
- Min image DPI: 300
- Fonts: All embedded, whitelist enforced
- Total ink coverage: <= 320%
- No transparency

## Architecture

```
Editor finalises page -> M4 emits PAGE_FINALISED event
  -> M5 receives event, runs preflight
  -> if pass: render PDF via WeasyPrint, upload to S3, emit PDF_EXPORTED
  -> if fail: emit PREFLIGHT_FAILED, alert operator
```
