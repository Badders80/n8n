# We use the Debian-based image because it's easier to install media tools
FROM n8nio/n8n:latest-debian

USER root

# Install FFmpeg and basic networking tools (Buster is EOL, use archive repos)
RUN sed -i \
        -e 's|deb.debian.org/debian|archive.debian.org/debian|g' \
        -e 's|security.debian.org/debian-security|archive.debian.org/debian-security|g' \
        /etc/apt/sources.list \
    && sed -i '/buster-updates/d' /etc/apt/sources.list \
    && apt-get -o Acquire::Check-Valid-Until=false update \
    && apt-get install -y \
    ffmpeg \
    curl \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Switch back to the default n8n user
USER node
