#!/bin/sh
set -eu

mkdir -p /app/data/repositories
chmod 0777 /app/data/repositories

exec "$@"
