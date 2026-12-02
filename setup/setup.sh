#!/usr/bin/env bash
# Bootstraps Elasticsearch security and index management for the lab.
# Idempotent: every call is a PUT/POST that can be replayed safely.
set -euo pipefail

ES="${ES_URL:-http://elasticsearch:9200}"
AUTH="elastic:${ELASTIC_PASSWORD}"

log() { echo "[setup] $*"; }

es() { # usage: es METHOD PATH [JSON]
  local method=$1 path=$2 body=${3:-}
  if [[ -n "$body" ]]; then
    curl -sS --fail-with-body -u "$AUTH" -X "$method" "$ES$path" \
      -H 'Content-Type: application/json' -d "$body"
  else
    curl -sS --fail-with-body -u "$AUTH" -X "$method" "$ES$path"
  fi
  echo
}

log "Waiting for Elasticsearch at $ES ..."
until curl -s -u "$AUTH" "$ES/_cluster/health?wait_for_status=yellow&timeout=5s" | grep -q '"status"'; do
  sleep 3
done
log "Elasticsearch is up."

# ---------------------------------------------------------------- built-in users
log "Setting kibana_system password"
es POST /_security/user/kibana_system/_password \
  "{\"password\":\"${KIBANA_SYSTEM_PASSWORD}\"}"

# ---------------------------------------------------------------- roles (least privilege)
log "Role logstash_writer (write-only on apache-*)"
es PUT /_security/role/logstash_writer '{
  "cluster": ["monitor"],
  "indices": [{
    "names": ["apache-*"],
    "privileges": ["create_doc", "create_index", "view_index_metadata", "auto_configure"]
  }]
}'

log "Role filebeat_writer (publish-only on filebeat-*)"
es PUT /_security/role/filebeat_writer '{
  "cluster": ["monitor", "read_ilm", "read_pipeline"],
  "indices": [{
    "names": ["filebeat-*"],
    "privileges": ["create_doc", "view_index_metadata", "auto_configure"]
  }]
}'

log "Role logs_reader (read-only analyst access)"
es PUT /_security/role/logs_reader '{
  "cluster": ["monitor", "read_ilm"],
  "indices": [{
    "names": ["apache-*", "filebeat-*"],
    "privileges": ["read", "view_index_metadata", "monitor"]
  }]
}'

# ---------------------------------------------------------------- service & human users
log "User logstash_internal"
es PUT /_security/user/logstash_internal "{
  \"password\": \"${LOGSTASH_INTERNAL_PASSWORD}\",
  \"roles\": [\"logstash_writer\"],
  \"full_name\": \"Logstash service account\"
}"

log "User filebeat_internal"
es PUT /_security/user/filebeat_internal "{
  \"password\": \"${FILEBEAT_INTERNAL_PASSWORD}\",
  \"roles\": [\"filebeat_writer\"],
  \"full_name\": \"Filebeat service account\"
}"

log "User ${LAB_USER} (Kibana analyst)"
es PUT "/_security/user/${LAB_USER}" "{
  \"password\": \"${LAB_USER_PASSWORD}\",
  \"roles\": [\"kibana_admin\", \"logs_reader\"],
  \"full_name\": \"Syrine Guesmi\"
}"

# ---------------------------------------------------------------- index lifecycle
log "ILM policy apache-logs-retention (delete daily indices after 30 days)"
es PUT /_ilm/policy/apache-logs-retention '{
  "policy": {
    "phases": {
      "hot":    { "min_age": "0ms", "actions": { "set_priority": { "priority": 100 } } },
      "delete": { "min_age": "30d", "actions": { "delete": {} } }
    }
  }
}'

log "Index template apache-logs (ECS mapping for apache-*)"
es PUT /_index_template/apache-logs '{
  "index_patterns": ["apache-*"],
  "priority": 200,
  "template": {
    "settings": {
      "number_of_shards": 1,
      "number_of_replicas": 0,
      "refresh_interval": "5s",
      "index.lifecycle.name": "apache-logs-retention"
    },
    "mappings": {
      "dynamic_templates": [{
        "strings_as_keyword": {
          "match_mapping_type": "string",
          "unmatch": "message",
          "mapping": { "type": "keyword", "ignore_above": 1024 }
        }
      }],
      "properties": {
        "@timestamp": { "type": "date" },
        "message":    { "type": "text" },
        "event":      { "properties": { "original": { "type": "keyword", "index": false, "doc_values": false } } },
        "source": {
          "properties": {
            "address": { "type": "keyword" },
            "ip":      { "type": "ip" },
            "geo":     { "properties": { "location": { "type": "geo_point" } } }
          }
        },
        "url":  { "properties": { "original": { "type": "keyword" } } },
        "http": {
          "properties": {
            "request":  { "properties": { "method": { "type": "keyword" }, "referrer": { "type": "keyword" } } },
            "response": { "properties": {
              "status_code": { "type": "integer" },
              "body": { "properties": { "bytes": { "type": "long" } } }
            } },
            "version": { "type": "keyword" }
          }
        }
      }
    }
  },
  "_meta": { "description": "Lab 7 - Apache access logs parsed by Logstash (ECS)" }
}'

log "Done."
