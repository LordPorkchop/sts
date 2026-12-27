# ---------------------------------------------------------------
# Base image
# ---------------------------------------------------------------
FROM python:3.13.17-slim-bookworm

# ---------------------------------------------------------------
# Environment configuration
# ---------------------------------------------------------------
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYGAME_HIDE_SUPPORT_PROMPT=1

# ---------------------------------------------------------------
# System dependencies
# ---------------------------------------------------------------
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    curl \
    build-essential \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# ---------------------------------------------------------------
# Working directory
# ---------------------------------------------------------------
WORKDIR /workspace
