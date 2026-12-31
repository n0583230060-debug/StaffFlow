#!/bin/sh
# Runs inside the image build. Adds every crt file from docker/certs to the trusted certificates,
# for filtered internet that replaces SSL certificates. Nothing is turned off. An empty folder changes nothing.
set -e
out=/usr/local/share/extra-ca.pem
: > "$out"
for f in /tmp/certs/*.crt; do
  [ -e "$f" ] || continue
  if grep -q 'BEGIN CERTIFICATE' "$f"; then
    cat "$f" >> "$out"
    echo "certificate added: $(basename "$f")"
  else
    echo "skipped, not a certificate: $(basename "$f")"
  fi
done
if [ -s "$out" ] && [ -d /usr/local/share/ca-certificates ] && command -v update-ca-certificates >/dev/null; then
  cp "$out" /usr/local/share/ca-certificates/extra-ca.crt
  update-ca-certificates >/dev/null
fi
