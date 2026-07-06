ARG SERVICE_NAME=content-intake
FROM toofan-backend-base:latest
LABEL service="content-intake"
EXPOSE 8001
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]
