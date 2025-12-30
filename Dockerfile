# We use the Debian-based image because it's easier to install media tools
FROM n8nio/n8n:latest-debian

USER root

# Install FFmpeg and basic networking tools
RUN apt-get update && apt-get install -y \
    ffmpeg \
    curl \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Switch back to the default n8n user
USER node
