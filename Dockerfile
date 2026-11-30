FROM python:3.11-slim

WORKDIR /app
COPY src/ ./src/
COPY examples/valid-batch.json ./examples/valid-batch.json

USER 10001:10001
ENTRYPOINT ["python", "-B", "-m", "src"]
CMD ["examples/valid-batch.json"]
