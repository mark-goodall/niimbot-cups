#!/bin/sh
# Start the CUPS test container with the repo mounted and the USB printer passed through,
# install the driver with install.sh, and create queue D110.
#   tests/docker/run.sh [device]     default /dev/ttyACM0
# Then: docker exec -it niimbot-cups-test bash
set -e
repo=$(cd "$(dirname "$0")/../.." && pwd)
dev=${1:-/dev/ttyACM0}
docker rm -f niimbot-cups-test >/dev/null 2>&1 || true
docker run -d --name niimbot-cups-test --platform linux/arm64 \
    --device "$dev:$dev" -v "$repo:/src" niimbot-cups-test sleep infinity >/dev/null
docker exec niimbot-cups-test sh -c "
    set -e
    cd /src && ./install.sh >/dev/null
    sed -i 's/^LogLevel .*/LogLevel debug/' /etc/cups/cupsd.conf
    cupsd
    sleep 2
    lpadmin -p D110 -E -v niimbot:$dev -P /usr/share/ppd/niimbot/niimbot-d110.ppd -D 'Niimbot D110'
    lpoptions -d D110 >/dev/null
    lpstat -t
"
