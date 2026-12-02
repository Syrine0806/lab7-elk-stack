#!/usr/bin/env sh
# Generates a .env file with strong random secrets (idempotent: never overwrites).
set -eu
cd "$(dirname "$0")/.."

if [ -f .env ]; then
  echo ".env already exists — leaving it untouched."
  exit 0
fi

gen() { openssl rand -base64 48 | tr -dc 'A-Za-z0-9' | cut -c1-"${1:-24}"; }

umask 077
sed \
  -e "s/^ELASTIC_PASSWORD=.*/ELASTIC_PASSWORD=$(gen)/" \
  -e "s/^KIBANA_SYSTEM_PASSWORD=.*/KIBANA_SYSTEM_PASSWORD=$(gen)/" \
  -e "s/^LOGSTASH_INTERNAL_PASSWORD=.*/LOGSTASH_INTERNAL_PASSWORD=$(gen)/" \
  -e "s/^FILEBEAT_INTERNAL_PASSWORD=.*/FILEBEAT_INTERNAL_PASSWORD=$(gen)/" \
  -e "s/^LAB_USER_PASSWORD=.*/LAB_USER_PASSWORD=$(gen 16)/" \
  -e "s/^KIBANA_ENCRYPTION_KEY=.*/KIBANA_ENCRYPTION_KEY=$(gen 48)/" \
  .env.example > .env

echo ".env created with random secrets (mode 600)."
