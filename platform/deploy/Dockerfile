FROM python:3.12-slim

LABEL maintainer="Patriarchabraham"
LABEL description="AILEX Pilot — Production AI Co-Pilot"
LABEL version="1.0.0"

WORKDIR /app

# System deps
RUN apt-get update && apt-get install -y \
    git curl nodejs npm ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Python deps
COPY requirements_v5.txt .
RUN pip install --no-cache-dir -r requirements_v5.txt

# Copy source
COPY ailex_mythos_v5/ ./ailex_mythos_v5/
COPY ailex_mythos_v6/ ./ailex_mythos_v6/
COPY ailex_vision/    ./ailex_vision/
COPY ailex_pilot/     ./ailex_pilot/
COPY ailex_mythos_core.py .

# Env vars (override at runtime)
ENV ANTHROPIC_API_KEY=""
ENV REPLICATE_API_TOKEN=""
ENV TOGETHER_API_KEY=""
ENV GITHUB_TOKEN=""
ENV AILEX_SESSION_BUDGET="10.0"
ENV AILEX_PROJECT_DIR="/workspace"
ENV WEBHOOK_PORT="8765"

# Volume for project files
VOLUME ["/workspace"]

# Expose webhook port
EXPOSE 8765

# Default: start pilot CLI
ENTRYPOINT ["python", "-m", "ailex_pilot.cli"]
CMD ["--help"]
