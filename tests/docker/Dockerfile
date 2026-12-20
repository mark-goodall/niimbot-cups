# CUPS + glabels test environment for the niimbot backend (no root needed on the host).
#   docker build -t niimbot-cups-test tests/docker
#   tests/docker/run.sh
FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
        cups cups-client cups-filters cups-bsd ghostscript poppler-utils \
        glabels glabels-data python3 python3-gi python3-gi-cairo gir1.2-gtk-3.0 xvfb xauth \
        bluez fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*
