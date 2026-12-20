#!/bin/sh
# Set the Debian package version from a semantic-version tag.
#   tools/set_version.sh v1.2.3        -> 1.2.3
#   tools/set_version.sh v1.2.3-rc.1   -> 1.2.3~rc.1  (sorts before 1.2.3)
# Prepends a debian/changelog entry and prints the Debian version.
set -e
tag=${1:?usage: set_version.sh vX.Y.Z[-pre]}
echo "$tag" | grep -Eq '^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(-[0-9A-Za-z.-]+)?$' \
    || { echo "not a semantic version tag: $tag" >&2; exit 1; }
version=$(echo "${tag#v}" | sed 's/-/~/')
cd "$(dirname "$0")/.."
if ! head -1 debian/changelog | grep -q "($version)"; then
    tmp=$(mktemp)
    {
        echo "niimbot-cups ($version) unstable; urgency=medium"
        echo
        echo "  * Release $tag."
        echo
        echo " -- Mark Goodall <mark.goodall@gmail.com>  $(LC_ALL=C date -R)"
        echo
        cat debian/changelog
    } > "$tmp"
    mv "$tmp" debian/changelog
fi
echo "$version"
