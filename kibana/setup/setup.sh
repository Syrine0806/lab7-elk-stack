#!/bin/sh
# Creates the apache-* data view and imports the lab dashboard (idempotent).
set -eu

KIBANA="${KIBANA_URL:-http://kibana:5601}"
AUTH="elastic:${ELASTIC_PASSWORD}"

echo "[kibana-setup] Waiting for Kibana at $KIBANA ..."
until curl -s -o /dev/null -w '%{http_code}' -u "$AUTH" "$KIBANA/api/status" | grep -q 200; do
  sleep 5
done

echo "[kibana-setup] Data view apache-* (time field @timestamp)"
curl -sS --fail-with-body -u "$AUTH" -X POST "$KIBANA/api/data_views/data_view" \
  -H 'kbn-xsrf: true' -H 'Content-Type: application/json' \
  -d '{
    "override": true,
    "data_view": {
      "id": "lab7-apache",
      "title": "apache-*",
      "name": "apache-* (Logstash)",
      "timeFieldName": "@timestamp"
    }
  }' > /dev/null

echo "[kibana-setup] Importing visualizations and dashboard"
curl -sS --fail-with-body -u "$AUTH" -X POST "$KIBANA/api/saved_objects/_import?overwrite=true" \
  -H 'kbn-xsrf: true' \
  -F file=@/kibana-setup/apache-dashboard.ndjson
echo
echo "[kibana-setup] Done."
