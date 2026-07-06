# Editorial Palette Service (M2)

Scores and prioritises submitted stories. Exposes a sortable palette for desk editors.

## Endpoints

| Method | Path                              | Description                |
|--------|-----------------------------------|----------------------------|
| GET    | /api/v1/palette/stories           | List stories by score      |
| POST   | /api/v1/palette/stories/{id}/score| Re-score a story           |
| POST   | /api/v1/palette/stories/{id}/assign| Assign story to a page    |
