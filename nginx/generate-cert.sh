#!/bin/sh
# Keep the local private key outside Git and outside the nginx image.
set -eu

cert_dir="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)/certs"
umask 077
mkdir -p "$cert_dir"

if [ -s "$cert_dir/localhost.crt" ] && [ -s "$cert_dir/localhost.key" ] &&
    openssl x509 -in "$cert_dir/localhost.crt" -noout -checkend 86400 >/dev/null 2>&1; then
    printf 'Existing certificate: %s\n' "$cert_dir/localhost.crt"
    exit 0
fi

openssl req -x509 -newkey rsa:2048 -nodes -days 30 \
    -subj '/CN=localhost' \
    -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1' \
    -keyout "$cert_dir/localhost.key" \
    -out "$cert_dir/localhost.crt"
chmod 644 "$cert_dir/localhost.crt"
printf 'Generated certificate: %s\n' "$cert_dir/localhost.crt"
