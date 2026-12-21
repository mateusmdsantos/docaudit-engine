FROM python:3.13-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir '.[pdf,yaml]' && useradd --create-home docaudit
USER docaudit
WORKDIR /data
ENTRYPOINT ["docaudit"]
