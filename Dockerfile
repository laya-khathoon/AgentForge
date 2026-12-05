# AgentForge image: the web UI plus the agent core.
# Ollama stays on the host; the container reaches it through OLLAMA_BASE_URL.
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY tests ./tests

# Default reaches Ollama running on the Docker host (Windows/macOS). On Linux,
# add --add-host=host.docker.internal:host-gateway to the docker run command.
ENV OLLAMA_BASE_URL=http://host.docker.internal:11434

EXPOSE 8000
CMD ["python", "-m", "app.web"]
