#!/usr/bin/env python3
"""Builds apache-dashboard.ndjson (Kibana saved objects) for the Lab 7 dashboard.

Run:  python3 kibana/setup/build_ndjson.py
The generated file is committed; this script documents how it was produced.
"""
import json
from pathlib import Path

DATA_VIEW = "lab7-apache"
LENS_VERSION = "8.9.0"


def lens(obj_id, title, vis_type, columns, column_order, visualization, query=""):
    return {
        "type": "lens",
        "id": obj_id,
        "typeMigrationVersion": LENS_VERSION,
        "attributes": {
            "title": title,
            "description": "",
            "visualizationType": vis_type,
            "state": {
                "datasourceStates": {
                    "formBased": {
                        "layers": {
                            "layer1": {
                                "columns": columns,
                                "columnOrder": column_order,
                                "incompleteColumns": {},
                            }
                        }
                    }
                },
                "visualization": visualization,
                "query": {"query": query, "language": "kuery"},
                "filters": [],
            },
        },
        "references": [
            {"type": "index-pattern", "id": DATA_VIEW,
             "name": "indexpattern-datasource-layer-layer1"}
        ],
    }


date_hist = {
    "label": "@timestamp", "dataType": "date", "operationType": "date_histogram",
    "sourceField": "@timestamp", "isBucketed": True, "scale": "interval",
    "params": {"interval": "auto", "includeEmptyRows": True, "dropPartials": False},
}
count = {
    "label": "Nombre de requêtes", "customLabel": True, "dataType": "number",
    "operationType": "count", "sourceField": "___records___",
    "isBucketed": False, "scale": "ratio", "params": {"emptyAsNull": True},
}

# 1) Metric — unique visitors (distinct client IPs; the lab used `host`,
#    which is the Logstash host, so it always shows 1).
unique_visitors = lens(
    "lab7-lens-unique-visitors", "Visiteurs uniques", "lnsMetric",
    {"col1": {
        "label": "Visiteurs uniques", "customLabel": True, "dataType": "number",
        "operationType": "unique_count", "sourceField": "source.address",
        "isBucketed": False, "scale": "ratio", "params": {"emptyAsNull": True}}},
    ["col1"],
    {"layerId": "layer1", "layerType": "data", "metricAccessor": "col1"},
)

# 2) Area — average response size over time.
avg_bytes = lens(
    "lab7-lens-avg-bytes", "Taille moyenne des réponses (octets)", "lnsXY",
    {"col1": date_hist,
     "col2": {
         "label": "Taille moyenne (octets)", "customLabel": True, "dataType": "number",
         "operationType": "average", "sourceField": "http.response.body.bytes",
         "isBucketed": False, "scale": "ratio", "params": {"emptyAsNull": True}}},
    ["col1", "col2"],
    {"legend": {"isVisible": True, "position": "right"},
     "valueLabels": "hide", "fittingFunction": "Linear",
     "preferredSeriesType": "area",
     "layers": [{"layerId": "layer1", "layerType": "data", "seriesType": "area",
                 "xAccessor": "col1", "accessors": ["col2"]}]},
)

# 3) Data table — top URLs in error (response is not 200).
error_urls = lens(
    "lab7-lens-error-urls", "URIs en erreur (code HTTP ≠ 200)", "lnsDatatable",
    {"col1": {
        "label": "URL", "customLabel": True, "dataType": "string",
        "operationType": "terms", "sourceField": "url.original",
        "isBucketed": True, "scale": "ordinal",
        "params": {"size": 10, "orderBy": {"type": "column", "columnId": "col3"},
                   "orderDirection": "desc", "otherBucket": False,
                   "missingBucket": False}},
     "col2": {
        "label": "Code HTTP", "customLabel": True, "dataType": "number",
        "operationType": "terms", "sourceField": "http.response.status_code",
        "isBucketed": True, "scale": "ordinal",
        "params": {"size": 5, "orderBy": {"type": "column", "columnId": "col3"},
                   "orderDirection": "desc", "otherBucket": False,
                   "missingBucket": False}},
     "col3": count},
    ["col1", "col2", "col3"],
    {"layerId": "layer1", "layerType": "data",
     "columns": [{"columnId": "col1"}, {"columnId": "col2"}, {"columnId": "col3"}]},
    query="NOT http.response.status_code : 200",
)

# 4) Bonus — requests over time split by HTTP status code.
status_over_time = lens(
    "lab7-lens-status-over-time", "Requêtes par code HTTP dans le temps", "lnsXY",
    {"col1": date_hist,
     "col2": {
         "label": "Code HTTP", "customLabel": True, "dataType": "number",
         "operationType": "terms", "sourceField": "http.response.status_code",
         "isBucketed": True, "scale": "ordinal",
         "params": {"size": 6, "orderBy": {"type": "column", "columnId": "col3"},
                    "orderDirection": "desc", "otherBucket": True,
                    "missingBucket": False}},
     "col3": count},
    ["col2", "col1", "col3"],
    {"legend": {"isVisible": True, "position": "right"},
     "valueLabels": "hide", "preferredSeriesType": "bar_stacked",
     "layers": [{"layerId": "layer1", "layerType": "data",
                 "seriesType": "bar_stacked", "xAccessor": "col1",
                 "splitAccessor": "col2", "accessors": ["col3"]}]},
)

panels_layout = [
    (unique_visitors, {"x": 0, "y": 0, "w": 12, "h": 12}),
    (error_urls, {"x": 12, "y": 0, "w": 36, "h": 12}),
    (avg_bytes, {"x": 0, "y": 12, "w": 24, "h": 15}),
    (status_over_time, {"x": 24, "y": 12, "w": 24, "h": 15}),
]

panels, refs = [], []
for i, (obj, grid) in enumerate(panels_layout, start=1):
    pid = f"p{i}"
    panels.append({"type": "lens", "panelIndex": pid,
                   "gridData": {**grid, "i": pid},
                   # the metric already shows its label: hide the duplicate panel title
                   "embeddableConfig": {"hidePanelTitles": True} if i == 1 else {},
                   "panelRefName": f"panel_{pid}"})
    refs.append({"name": f"{pid}:panel_{pid}", "type": "lens", "id": obj["id"]})

dashboard = {
    "type": "dashboard",
    "id": "lab7-apache-dashboard",
    "typeMigrationVersion": "8.9.0",
    "attributes": {
        "title": "Lab 7 — Apache (Logstash) — Syrine Guesmi",
        "description": "Logs d'accès Apache traités par Logstash (index apache-*)",
        "panelsJSON": json.dumps(panels, ensure_ascii=False),
        "optionsJSON": json.dumps({"useMargins": True, "syncColors": False,
                                   "syncCursor": True, "syncTooltips": False,
                                   "hidePanelTitles": False}),
        "timeRestore": True,
        "timeFrom": "now-15m",
        "timeTo": "now",
        "refreshInterval": {"pause": False, "value": 10000},
        "kibanaSavedObjectMeta": {"searchSourceJSON": json.dumps(
            {"query": {"query": "", "language": "kuery"}, "filter": []})},
    },
    "references": refs,
}

out = Path(__file__).with_name("apache-dashboard.ndjson")
objects = [o for o, _ in panels_layout] + [dashboard]
out.write_text("".join(json.dumps(o, ensure_ascii=False) + "\n" for o in objects),
               encoding="utf-8")
print(f"wrote {out} ({len(objects)} objects)")
