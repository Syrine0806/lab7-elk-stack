#!/usr/bin/env sh
# Quick end-to-end checks of the lab (reads credentials from .env).
set -eu
cd "$(dirname "$0")/.."
# shellcheck disable=SC1091
. ./.env

ES="http://localhost:9200"
AUTH="elastic:${ELASTIC_PASSWORD}"

echo "== Elasticsearch (curl localhost:9200)"
curl -s -u "$AUTH" "$ES"
echo
echo "== Cluster health"
curl -s -u "$AUTH" "$ES/_cat/health?v&h=cluster,status,node.total,shards,unassign,active_shards_percent"
echo
echo "== Indices apache-* and filebeat-*"
curl -s -u "$AUTH" "$ES/_cat/indices/apache-*,.ds-filebeat-*?v&s=index&h=health,status,index,docs.count,store.size"
echo
echo "== Documents by HTTP status (apache-*)"
curl -s -u "$AUTH" "$ES/apache-*/_search?size=0" -H 'Content-Type: application/json' -d '{
  "aggs": { "status": { "terms": { "field": "http.response.status_code" } } }
}' | python3 -c 'import sys,json
d=json.load(sys.stdin)
print("total:", d["hits"]["total"]["value"])
for b in d["aggregations"]["status"]["buckets"]:
    print("  %s: %s" % (b["key"], b["doc_count"]))'
echo
echo "== Least privilege: logstash_internal must NOT be able to read apache-*"
curl -s -o /dev/null -w "HTTP %{http_code} (403 expected)\n" \
  -u "logstash_internal:${LOGSTASH_INTERNAL_PASSWORD}" "$ES/apache-*/_search"
echo
echo "== Anonymous access must be refused"
curl -s -o /dev/null -w "HTTP %{http_code} (401 expected)\n" "$ES/_cat/indices"
