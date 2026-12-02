# Lab 7 — Stack ELK (Elasticsearch · Logstash · Kibana) + Filebeat

**Auteure :** Syrine Guesmi
**Sujet :** installation de la stack ELK et analyse en temps réel des logs d'accès Apache
(pipeline Logstash puis module Filebeat Apache).

📄 Compte rendu avec captures d'écran : [`docs/Compte-rendu-Lab7-ELK-Syrine-Guesmi.pdf`](docs/Compte-rendu-Lab7-ELK-Syrine-Guesmi.pdf)

---

## Architecture

```
                         ┌───────────────────────── réseau Docker "elk" ─────────────────────────┐
 navigateur / trafic ──► │  apache (httpd 2.4) ──► volume apache_logs (/var/log/apache2/*.log)   │
                         │                               │                     │                 │
                         │                (lecture seule)│      (lecture seule)│                 │
                         │                               ▼                     ▼                 │
                         │                 logstash (pipeline apache)   filebeat (module apache)│
                         │                   grok · date · geoip ·              │                 │
                         │                   useragent                          │ ingest pipeline │
                         │                               ▼                      ▼                 │
                         │                     elasticsearch  ◄─────────────────┘                 │
                         │                    apache-YYYY.MM.dd       filebeat-8.19.26 (data stream)
                         │                               ▲                                        │
                         │                            kibana                                      │
                         └───────────────────────────────────────────────────────────────────────┘
   127.0.0.1:9200 (ES) · 127.0.0.1:5601 (Kibana) · 127.0.0.1:8081 (Apache) · 127.0.0.1:9600 (API Logstash)
```

| Service          | Rôle                                                                          |
|------------------|-------------------------------------------------------------------------------|
| `elasticsearch`  | Stockage / recherche, nœud unique, sécurité activée                           |
| `setup`          | (one-shot) utilisateurs, rôles, politique ILM, template d'index `apache-*`    |
| `kibana`         | Visualisation                                                                 |
| `kibana-setup`   | (one-shot) data view `apache-*` + tableau de bord du lab (saved objects)      |
| `logstash`       | Pipeline `apache` : fichier → grok/date/geoip/useragent → `apache-%{+YYYY.MM.dd}` |
| `apache`         | Source de logs (format *combined*, comme `/var/log/apache2` sous Ubuntu)      |
| `filebeat-setup` | (one-shot) `filebeat setup` : template, ILM, ingest pipelines, dashboards     |
| `filebeat`       | Module `apache` (access + error) → Elasticsearch                              |
| `traffic`        | (profil optionnel) générateur de requêtes HTTP 200/403/404                    |

## Démarrage rapide

Prérequis : Docker + Docker Compose v2, ~4 Go de RAM libres.

```bash
make up        # génère .env (secrets aléatoires), démarre ES -> Kibana -> Logstash -> Filebeat
make traffic   # envoie 200 requêtes HTTP sur Apache (COUNT=500 DELAY=0.2 make traffic)
make verify    # santé du cluster, index, nombre de documents, contrôles de sécurité
```

| URL                        | Identifiants                                                |
|----------------------------|-------------------------------------------------------------|
| http://localhost:5601      | `syrine` / `LAB_USER_PASSWORD` (dans `.env`)                |
| http://localhost:9200      | `elastic` / `ELASTIC_PASSWORD` (administration uniquement)  |
| http://localhost:8081      | site Apache de démonstration                                |

Autres commandes : `make ps`, `make logs`, `make test-pipeline` (équivalent de `logstash -t`),
`make debug-pipeline` (sortie `rubydebug`), `make down`, `make clean` (supprime les volumes).

## Bonnes pratiques appliquées

| Lab (énoncé)                                              | Réalisation                                                                                                   |
|-----------------------------------------------------------|---------------------------------------------------------------------------------------------------------------|
| Même version sur toute la stack (7.8.0)                    | Version unique **épinglée** `ELASTIC_VERSION=8.19.26` pour ES, Kibana, Logstash et Filebeat                      |
| Ordre ES → Kibana → Logstash                               | Imposé par `depends_on` + *healthchecks* (pas d'attente manuelle)                                              |
| `apt-key add` (déprécié)                                   | Images officielles `docker.elastic.co` (signées), installation reproductible                                   |
| `-Xms512mo` (invalide)                                      | `ES_JAVA_OPTS=-Xms512m -Xmx512m` (+ `mem_limit` par conteneur)                                                 |
| ES ouvert sans authentification                            | `xpack.security.enabled=true`, accès anonyme refusé (401)                                                      |
| Un seul compte pour tout                                   | Comptes de service à **moindre privilège** : `logstash_internal` (écriture `apache-*`), `filebeat_internal`, analyste `syrine` (lecture) |
| Mots de passe en clair dans les fichiers                   | Secrets dans `.env` (généré, `chmod 600`, ignoré par git) ; `.env.example` versionné                           |
| Ports exposés sur toutes les interfaces                    | Ports publiés sur `127.0.0.1` uniquement                                                                      |
| `usermod -aG adm logstash`                                  | Volume de logs monté **en lecture seule** dans Logstash et Filebeat                                            |
| `sincedb_path => /dev/null`                                 | sincedb persistant (pas de ré-ingestion au redémarrage) ; `/dev/null` réservé aux tests                        |
| Champs `clientip`, `response`, `bytes`                      | Champs **ECS** (`source.address`, `http.response.status_code`, `http.response.body.bytes`…) compatibles Filebeat |
| Mapping dynamique, index *yellow*                           | Template d'index explicite (types `integer`, `ip`, `geo_point`), 0 réplica sur nœud unique → *green*          |
| Pas de rétention                                           | Politique **ILM** : suppression des index `apache-*` après 30 jours                                            |
| Index pattern / dashboard créés à la main                   | Data view + dashboard **as code** (`kibana/setup/*.ndjson`), réimportables                                     |
| « Visiteurs uniques » = *unique count* de `host`            | *Unique count* de `source.address` (IP client) — `host` est la machine Logstash, toujours 1                    |
| `filebeat modules enable apache`                            | `filebeat/modules.d/apache.yml` versionné ; `filebeat setup` exécuté une seule fois par un service dédié        |

## Arborescence

```
.
├── docker-compose.yml          # toute la stack
├── .env.example                # variables (copier en .env ou `make init`)
├── Makefile                    # raccourcis
├── setup/setup.sh              # sécurité + ILM + template d'index
├── kibana/
│   ├── config/kibana.yml
│   └── setup/                  # data view + dashboard (ndjson + générateur)
├── logstash/
│   ├── config/{logstash.yml,pipelines.yml}
│   └── pipeline/apache.conf    # input / filter / output du lab
├── filebeat/
│   ├── filebeat.yml
│   └── modules.d/apache.yml
├── apache/                     # image httpd écrivant /var/log/apache2/{access,error}.log
├── scripts/                    # init-env, generate-traffic, verify
└── docs/
    ├── Compte-rendu-Lab7-ELK-Syrine-Guesmi.pdf
    ├── screenshots/            # captures d'écran de la réalisation
    └── report/                 # scripts : captures (Playwright) + génération du PDF
```

Régénérer les captures et le PDF (stack démarrée) :

```bash
python3 -m venv .venv && .venv/bin/pip install playwright && .venv/bin/playwright install chromium
.venv/bin/python docs/report/kibana_shots.py     # captures Kibana / Apache
.venv/bin/python docs/report/build_report.py     # docs/Compte-rendu-Lab7-ELK-Syrine-Guesmi.pdf
```
