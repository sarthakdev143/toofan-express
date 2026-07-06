# Content Intake Service (M1)

Handles reporter-facing operations: story submission, draft management, image upload.

## Endpoints

| Method | Path                          | Description                       |
|--------|-------------------------------|-----------------------------------|
| GET    | /health                       | Liveness probe                    |
| GET    | /health/ready                 | Readiness probe (DB ping)         |
| POST   | /api/v1/stories               | Submit a new story                |
| GET    | /api/v1/stories               | List stories (filterable)         |
| GET    | /api/v1/stories/{id}          | Get story by ID                   |
| PATCH  | /api/v1/stories/{id}          | Update story                      |
| POST   | /api/v1/stories/{id}/submit   | Move story to `submitted` status  |
| POST   | /api/v1/images                | Upload image (multipart/form-data)|

## Events Published

- `toofan.story.submitted` — when a story moves to `submitted` status
