#!/usr/bin/env python3
"""Builds docs/Compte-rendu-Lab7-ELK-Syrine-Guesmi.pdf from the screenshots and repo files.

usage: python docs/report/build_report.py   (requires `pip install playwright` + chromium)
"""
import html
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
SHOTS = ROOT / "docs" / "screenshots"
OUT_PDF = ROOT / "docs" / "Compte-rendu-Lab7-ELK-Syrine-Guesmi.pdf"
OUT_HTML = ROOT / "docs" / "_build" / "report.html"

fig_no = 0


def fig(name, caption, width="100%"):
    global fig_no
    fig_no += 1
    return (f'<figure><img src="{(SHOTS / name).as_uri()}" style="width:{width}">'
            f'<figcaption><b>Figure {fig_no}</b> — {caption}</figcaption></figure>')


def code(path, lang="", start=None, end=None, title=None):
    lines = (ROOT / path).read_text(encoding="utf-8").splitlines()
    if start or end:
        lines = lines[(start or 1) - 1:end]
    t = title or path
    return (f'<div class="code"><div class="code-t">{html.escape(t)}</div>'
            f'<pre>{html.escape(chr(10).join(lines))}</pre></div>')


ARCH_SVG = """
<svg viewBox="0 0 780 340" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Helvetica, Arial, sans-serif" font-size="12">
  <defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
    <path d="M0,0 L10,5 L0,10 z" fill="#46505f"/></marker></defs>
  <rect x="8" y="8" width="764" height="324" rx="10" fill="#f6f8fa" stroke="#c9d1d9" stroke-dasharray="5 4"/>
  <text x="22" y="30" fill="#57606a" font-size="11">Réseau Docker « elk » — Docker Compose (machine unique)</text>

  <rect x="24" y="130" width="110" height="48" rx="8" fill="#fff" stroke="#8c959f"/>
  <text x="79" y="151" text-anchor="middle" font-weight="bold">Navigateur</text>
  <text x="79" y="167" text-anchor="middle" fill="#57606a" font-size="10.5">+ générateur trafic</text>

  <rect x="168" y="130" width="110" height="48" rx="8" fill="#fde7e7" stroke="#d1242f"/>
  <text x="223" y="151" text-anchor="middle" font-weight="bold">Apache 2.4</text>
  <text x="223" y="167" text-anchor="middle" fill="#57606a" font-size="10.5">:8081 (localhost)</text>

  <rect x="312" y="124" width="122" height="60" rx="8" fill="#fff8c5" stroke="#bf8700"/>
  <text x="373" y="146" text-anchor="middle" font-weight="bold">volume</text>
  <text x="373" y="161" text-anchor="middle" font-size="10.5">/var/log/apache2</text>
  <text x="373" y="175" text-anchor="middle" fill="#57606a" font-size="10">access.log · error.log</text>

  <rect x="470" y="52" width="140" height="58" rx="8" fill="#e6f4ea" stroke="#1a7f37"/>
  <text x="540" y="74" text-anchor="middle" font-weight="bold">Logstash</text>
  <text x="540" y="89" text-anchor="middle" font-size="10.5">pipeline « apache »</text>
  <text x="540" y="102" text-anchor="middle" fill="#57606a" font-size="10">grok·date·geoip·useragent</text>

  <rect x="470" y="198" width="140" height="58" rx="8" fill="#e6f4ea" stroke="#1a7f37"/>
  <text x="540" y="220" text-anchor="middle" font-weight="bold">Filebeat</text>
  <text x="540" y="235" text-anchor="middle" font-size="10.5">module « apache »</text>
  <text x="540" y="248" text-anchor="middle" fill="#57606a" font-size="10">access + error</text>

  <rect x="640" y="112" width="104" height="84" rx="8" fill="#ddf4ff" stroke="#0969da"/>
  <text x="692" y="134" text-anchor="middle" font-weight="bold">Elastic-</text>
  <text x="692" y="148" text-anchor="middle" font-weight="bold">search</text>
  <text x="692" y="166" text-anchor="middle" font-size="9.5">apache-AAAA.MM.JJ</text>
  <text x="692" y="180" text-anchor="middle" font-size="9.5">filebeat-8.19.26</text>

  <rect x="640" y="250" width="104" height="48" rx="8" fill="#fbefff" stroke="#8250df"/>
  <text x="692" y="271" text-anchor="middle" font-weight="bold">Kibana</text>
  <text x="692" y="287" text-anchor="middle" fill="#57606a" font-size="10.5">:5601 (localhost)</text>

  <line x1="134" y1="154" x2="166" y2="154" stroke="#46505f" stroke-width="1.6" marker-end="url(#a)"/>
  <text x="150" y="146" text-anchor="middle" font-size="9.5" fill="#57606a">HTTP</text>
  <line x1="278" y1="154" x2="310" y2="154" stroke="#46505f" stroke-width="1.6" marker-end="url(#a)"/>
  <text x="294" y="146" text-anchor="middle" font-size="9.5" fill="#57606a">écrit</text>
  <path d="M434,140 C455,120 450,90 468,84" fill="none" stroke="#46505f" stroke-width="1.6" marker-end="url(#a)"/>
  <path d="M434,168 C455,190 450,220 468,226" fill="none" stroke="#46505f" stroke-width="1.6" marker-end="url(#a)"/>
  <text x="373" y="200" text-anchor="middle" font-size="9.5" fill="#57606a">lu en lecture seule</text>
  <path d="M610,82 C628,90 628,118 638,130" fill="none" stroke="#46505f" stroke-width="1.6" marker-end="url(#a)"/>
  <text x="648" y="102" font-size="9.5" fill="#57606a">logstash_internal</text>
  <path d="M610,226 C628,218 628,192 638,182" fill="none" stroke="#46505f" stroke-width="1.6" marker-end="url(#a)"/>
  <text x="612" y="274" text-anchor="end" font-size="9.5" fill="#57606a">filebeat_internal</text>
  <line x1="692" y1="248" x2="692" y2="198" stroke="#46505f" stroke-width="1.6" marker-end="url(#a)"/>
  <text x="700" y="226" font-size="9.5" fill="#57606a">kibana_system</text>

  <text x="24" y="320" font-size="10.5" fill="#57606a">One-shot : setup (users/rôles/ILM/template) · kibana-setup (data view + dashboard) · filebeat-setup (template, pipelines, dashboards)</text>
</svg>
"""

CSS = """
@page { size: A4; margin: 18mm 16mm 18mm 16mm; }
* { box-sizing: border-box; }
body { font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; color:#1f2328; font-size:10.4pt; line-height:1.5; }
h1 { font-size:20pt; margin:0 0 4mm; color:#0b3d62; }
h2 { font-size:14pt; color:#0b3d62; border-bottom:2px solid #0b3d62; padding-bottom:1.5mm; margin:9mm 0 3mm; break-after:avoid; }
h3 { font-size:11.5pt; color:#1f4e79; margin:6mm 0 2mm; break-after:avoid; }
p { margin:0 0 2.6mm; text-align:justify; }
ul { margin:0 0 3mm; padding-left:6mm; } li { margin-bottom:1mm; }
code { font-family: Menlo, Consolas, monospace; font-size:8.8pt; background:#eff2f5; padding:0 1.2mm; border-radius:2px; }
figure { margin:3mm 0 5mm; text-align:center; break-inside:avoid; }
figure img { border:1px solid #d0d7de; border-radius:4px; max-height:205mm; object-fit:contain; }
figcaption { font-size:8.8pt; color:#57606a; margin-top:1.5mm; }
table { width:100%; border-collapse:collapse; font-size:8.9pt; margin:2mm 0 4mm; break-inside:auto; }
th, td { border:1px solid #d0d7de; padding:1.4mm 2mm; vertical-align:top; text-align:left; }
th { background:#0b3d62; color:#fff; font-weight:600; }
tr { break-inside:avoid; } tr:nth-child(even) td { background:#f6f8fa; }
.code { margin:2mm 0 4mm; border:1px solid #d0d7de; border-radius:4px; break-inside:avoid; }
.code-t { background:#eff2f5; font: 8.5pt Menlo, Consolas, monospace; padding:1.2mm 2.5mm; border-bottom:1px solid #d0d7de; color:#57606a; }
.code pre { margin:0; padding:2.5mm; font: 8pt/1.4 Menlo, Consolas, monospace; white-space:pre-wrap; background:#fbfcfd; }
.note { background:#ddf4ff; border-left:4px solid #0969da; padding:2.5mm 3.5mm; margin:3mm 0; font-size:9.6pt; break-inside:avoid; }
.ok { background:#dafbe1; border-left:4px solid #1a7f37; padding:2.5mm 3.5mm; margin:3mm 0; font-size:9.6pt; break-inside:avoid; }
.pb { break-before:page; }
.cover { height:255mm; display:flex; flex-direction:column; justify-content:center; text-align:center; }
.cover .t1 { font-size:13pt; letter-spacing:.2em; color:#57606a; text-transform:uppercase; }
.cover .t2 { font-size:30pt; font-weight:700; color:#0b3d62; margin:6mm 0 3mm; }
.cover .t3 { font-size:14pt; color:#1f4e79; }
.cover .bar { width:60mm; height:3px; background:#0b3d62; margin:10mm auto; }
.cover .who { font-size:15pt; font-weight:600; }
.cover .meta { color:#57606a; margin-top:3mm; }
.toc { columns:2; font-size:10pt; } .toc div { margin-bottom:1.2mm; }
"""


def build():
    body = f"""
<section class="cover">
  <div class="t1">Compte rendu de TP</div>
  <div class="t2">Lab 7 — Stack ELK</div>
  <div class="t3">Elasticsearch · Logstash · Kibana · Filebeat<br>Analyse en temps réel des logs Apache</div>
  <div class="bar"></div>
  <div class="who">Réalisé par : Syrine Guesmi</div>
  <div class="meta">Décembre 2026 · Elastic Stack 8.19.26 · Docker Compose</div>
  <div class="meta">Code source : github.com/Syrine0806/lab7-elk-stack</div>
</section>

<h2 class="pb">Sommaire</h2>
<div class="toc">
<div>1. Objectifs du lab</div><div>2. Environnement et choix techniques</div>
<div>3. Architecture déployée</div><div>4. Bonnes pratiques appliquées</div>
<div>5. Installation de la stack</div><div>6. Pipeline Logstash sur les logs Apache</div>
<div>7. Exploitation dans Kibana</div><div>8. Tableau de bord du lab</div>
<div>9. Utilisation de Filebeat (module Apache)</div><div>10. Vérification finale</div>
<div>11. Difficultés rencontrées et solutions</div><div>12. Conclusion</div>
<div>Annexe — Installation native APT (Ubuntu)</div>
</div>

<h2>1. Objectifs du lab</h2>
<ul>
<li>Installer les composants de la stack ELK (Elasticsearch, Kibana, Logstash) <b>dans la même version</b> et dans l'ordre recommandé.</li>
<li>Collecter et analyser en temps réel les logs d'accès d'un serveur Apache avec un pipeline Logstash (<code>input</code> / <code>filter</code> / <code>output</code>).</li>
<li>Explorer les données dans Kibana (data view, Discover, filtres KQL) et construire un tableau de bord (visiteurs uniques, taille moyenne des réponses, URIs en erreur).</li>
<li>Mettre en place Filebeat et son module <code>apache</code>, avec les tableaux de bord préconstruits.</li>
<li>Appliquer les bonnes pratiques d'installation et d'exploitation (sécurité, reproductibilité, rétention).</li>
</ul>

<h2>2. Environnement et choix techniques</h2>
<p>L'énoncé décrit une installation par paquets APT sur une machine Linux. Le lab a été réalisé sur un poste
macOS (Apple Silicon) ; la méthode retenue est donc <b>Docker Compose</b> avec les images officielles
<code>docker.elastic.co</code>, l'une des méthodes d'installation officielles citées dans l'introduction de l'énoncé.
Chaque étape APT du lab a un équivalent direct (voir section 4 et annexe).</p>
<table>
<tr><th style="width:28%">Élément</th><th>Choix</th></tr>
<tr><td>Version de la stack</td><td><b>8.19.26</b> pour Elasticsearch, Kibana, Logstash et Filebeat — variable unique <code>ELASTIC_VERSION</code> (règle « même version sur l'ensemble de la pile »).</td></tr>
<tr><td>Orchestration</td><td>Docker Compose v2 — un fichier <code>docker-compose.yml</code>, ordre de démarrage piloté par <i>healthchecks</i>.</td></tr>
<tr><td>Source de logs</td><td>Apache httpd 2.4 écrivant <code>/var/log/apache2/access.log</code> et <code>error.log</code> au format <i>combined</i> (comme Ubuntu).</td></tr>
<tr><td>Mémoire</td><td>Heap Elasticsearch 512 Mo (valeur réduite proposée par le lab), heap Logstash 384 Mo, limites mémoire par conteneur.</td></tr>
<tr><td>Accès</td><td>Kibana <code>http://localhost:5601</code>, Elasticsearch <code>http://localhost:9200</code>, Apache <code>http://localhost:8081</code> — ports publiés sur <code>127.0.0.1</code> uniquement.</td></tr>
</table>

<h2>3. Architecture déployée</h2>
{ARCH_SVG}
<p style="font-size:9pt;color:#57606a;text-align:center">Figure 0 — Architecture : deux chaînes d'ingestion parallèles (Logstash → <code>apache-*</code> et Filebeat → <code>filebeat-*</code>) sur la même source de logs.</p>

<h2>4. Bonnes pratiques appliquées</h2>
<table>
<tr><th style="width:34%">Énoncé du lab</th><th>Réalisation (bonne pratique)</th></tr>
<tr><td>Même version sur toute la stack (ex. 7.8.0)</td><td>Version unique <b>épinglée</b> (8.19.26), jamais <code>latest</code>.</td></tr>
<tr><td>Ordre Elasticsearch → Kibana → Logstash</td><td>Imposé par <code>depends_on</code> + <i>healthchecks</i> (pas d'attente manuelle).</td></tr>
<tr><td><code>wget … | apt-key add -</code></td><td><code>apt-key</code> est déprécié : images officielles signées ; en natif, clé dans <code>/usr/share/keyrings</code> + <code>signed-by</code> (annexe).</td></tr>
<tr><td><code>-Xms512mo / -Xmx512mo</code></td><td>Syntaxe JVM correcte <code>-Xms512m -Xmx512m</code> (« mo » est refusé par la JVM), Xms = Xmx.</td></tr>
<tr><td>Elasticsearch ouvert sans authentification</td><td><code>xpack.security.enabled=true</code> : accès anonyme refusé (HTTP 401).</td></tr>
<tr><td>Un seul compte (ou aucun) pour tout</td><td><b>Moindre privilège</b> : <code>logstash_internal</code> (écriture seule sur <code>apache-*</code>), <code>filebeat_internal</code> (publication seule), <code>kibana_system</code>, analyste <code>syrine</code> (lecture). <code>elastic</code> réservé à l'initialisation.</td></tr>
<tr><td>Mots de passe dans les fichiers de config</td><td>Secrets aléatoires dans <code>.env</code> (généré, <code>chmod 600</code>, exclu de git) ; seul <code>.env.example</code> est versionné.</td></tr>
<tr><td><code>sudo usermod -aG adm logstash</code></td><td>Volume de logs monté <b>en lecture seule</b> dans Logstash et Filebeat.</td></tr>
<tr><td><code>sincedb_path =&gt; "/dev/null"</code></td><td>sincedb <b>persistant</b> : pas de ré-ingestion ni de doublons au redémarrage (vérifié : 451 lignes = 451 documents après redémarrage).</td></tr>
<tr><td>Champs <code>clientip</code>, <code>response</code>, <code>bytes</code></td><td>Schéma <b>ECS</b> (<code>source.address</code>, <code>http.response.status_code</code>, <code>http.response.body.bytes</code>…), identique à Filebeat ; enrichissement GeoIP + user-agent.</td></tr>
<tr><td>Mapping dynamique, index <i>yellow</i></td><td>Template d'index explicite (<code>integer</code>, <code>ip</code>, <code>geo_point</code>), 0 réplica sur nœud unique → cluster <b>green</b>.</td></tr>
<tr><td>Pas de rétention des index journaliers</td><td>Politique <b>ILM</b> <code>apache-logs-retention</code> : suppression après 30 jours.</td></tr>
<tr><td>Index pattern et dashboard créés à la main</td><td>Data view + visualisations Lens + dashboard <b>versionnés</b> (<code>kibana/setup/*.ndjson</code>) et importés automatiquement.</td></tr>
<tr><td>« Visiteurs uniques » = <i>Unique Count</i> de <code>host</code></td><td><i>Unique Count</i> de <code>source.address</code> (IP client) : <code>host</code> est la machine Logstash et vaut toujours 1.</td></tr>
<tr><td><code>filebeat modules enable apache</code></td><td><code>modules.d/apache.yml</code> versionné ; <code>filebeat setup</code> exécuté une fois par un service dédié.</td></tr>
<tr><td>Ports 9200 / 5601 sur toutes les interfaces</td><td>Ports liés à <code>127.0.0.1</code> ; rotation des logs Docker (<code>max-size</code>) ; <code>restart: unless-stopped</code>.</td></tr>
</table>

<h2 class="pb">5. Installation de la stack</h2>
<h3>5.1 Démarrage</h3>
<p>Une seule commande génère les secrets puis démarre les services dans l'ordre <b>Elasticsearch → Kibana → Logstash</b>
(puis Apache et Filebeat) : <code>make up</code>. Les services <i>one-shot</i> (<code>setup</code>, <code>kibana-setup</code>,
<code>filebeat-setup</code>) se terminent avec le code 0 une fois leur travail fait.</p>
{fig("01-docker-compose-ps.png", "État des services : tous les services longue durée sont <i>healthy</i>, les services d'initialisation terminés avec succès.")}
{code("docker-compose.yml", start=17, end=49, title="docker-compose.yml — service elasticsearch (extrait)")}

<h3>5.2 Elasticsearch — lancement et test</h3>
<p>Comme dans le lab, on interroge <code>localhost:9200</code>. La sécurité étant activée, la requête doit être authentifiée ;
une requête anonyme est refusée (401).</p>
{fig("02-elasticsearch-curl.png", "Réponse d'Elasticsearch 8.19.26 (cluster <code>elk-lab7</code>, nœud <code>es01</code>) et refus de l'accès anonyme.")}

<h3>5.3 Sécurité, rétention et mapping</h3>
<p>Le service <code>setup</code> (script <code>setup/setup.sh</code>, idempotent) initialise le mot de passe de <code>kibana_system</code>,
crée les rôles et utilisateurs à moindre privilège, la politique ILM et le template d'index <code>apache-logs</code>.</p>
{fig("03-setup-securite-ilm.png", "Sortie du bootstrap : rôles, utilisateurs, politique ILM et template d'index créés.", "88%")}

<h3>5.4 Kibana</h3>
<p>Kibana se connecte à Elasticsearch avec l'utilisateur <code>kibana_system</code> (configuration <code>kibana/config/kibana.yml</code>,
équivalent de <code>elasticsearch.hosts</code> du lab). La connexion se fait avec le compte analyste <code>syrine</code>.</p>
{fig("08-kibana-home.png", "Page d'accueil Kibana (http://localhost:5601), connectée avec l'utilisateur <code>syrine</code> (avatar SG).", "92%")}

<h2 class="pb">6. Pipeline Logstash sur les logs Apache</h2>
<h3>6.1 Source de logs : Apache</h3>
<p>Le conteneur Apache sert un petit site de démonstration et écrit ses logs au format <i>combined</i> dans un volume partagé.
Un générateur de trafic (<code>make traffic</code>) produit un mélange réaliste de requêtes 200, 403 et 404 ; les clients
sont simulés derrière un reverse proxy (<code>X-Forwarded-For</code> + <code>mod_remoteip</code>) afin d'avoir des IP publiques à géolocaliser.</p>
{fig("07-apache-site.png", "Page d'accueil Apache (http://localhost:8081).", "80%")}
{fig("06-apache-access-log.png", "Lignes de <code>/var/log/apache2/access.log</code> au format combined.")}

<h3>6.2 Fichier <code>apache.conf</code></h3>
<p>Le pipeline reprend les trois sections du lab : entrée <code>file</code>, filtres <code>grok</code> (<code>%{{COMBINEDAPACHELOG}}</code>),
<code>date</code> et <code>mutate</code>, sortie <code>elasticsearch</code> vers l'index journalier <code>apache-%{{+YYYY.MM.dd}}</code>. Il ajoute
l'enrichissement <code>geoip</code>/<code>useragent</code> et un interrupteur de debug (<code>LOGSTASH_DEBUG=true</code> active la sortie
<code>stdout {{ codec =&gt; rubydebug }}</code> du lab sans modifier le fichier).</p>
{code("logstash/pipeline/apache.conf", start=11)}

<h3>6.3 Debug : validation de la syntaxe puis exécution au premier plan</h3>
<p>Comme dans le lab, le service est d'abord arrêté, puis la configuration est validée avec <code>--config.test_and_exit</code> (<code>-t</code>).</p>
{fig("04-logstash-config-test.png", "Validation du pipeline : <i>Configuration OK</i>.")}
<p>Logstash est ensuite lancé au premier plan avec la sortie <code>rubydebug</code> ; chaque visite d'une page produit un événement structuré.
On retrouve les champs du lab sous leur nom ECS, avec la date réelle de la requête dans <code>@timestamp</code> (filtre <code>date</code>),
les entiers <code>status_code</code> / <code>bytes</code> et l'enrichissement géographique.</p>
{fig("05-logstash-debug-rubydebug.png", "Événement Logstash en sortie rubydebug (IP 81.2.69.142 géolocalisée à Bracknell, Royaume-Uni).", "82%")}

<h3>6.4 Index Elasticsearch</h3>
{fig("18-cat-indices.png", "<code>_cat/indices</code> : l'index journalier <code>apache-2026.12.02</code> est créé et <b>green</b> (0 réplica via le template).")}

<h2 class="pb">7. Exploitation dans Kibana</h2>
<h3>7.1 Data view (index pattern) <code>apache-*</code></h3>
<p>Le data view <code>apache-*</code> utilise <code>@timestamp</code> comme champ temporel. Il est créé par le service
<code>kibana-setup</code> (API Kibana) ; les types issus du template sont visibles (<code>ip</code>, <code>geo_point</code>, <code>number</code>…).</p>
{fig("09-data-view-apache.png", "Stack Management → Data Views → <code>apache-* (Logstash)</code>, champ temporel <code>@timestamp</code>.")}
{fig("10-index-management.png", "Stack Management → Index Management : index <code>apache-2026.12.02</code> et data stream Filebeat, tous deux <i>green</i>.")}
{fig("11-ilm-policy.png", "Politique ILM <code>apache-logs-retention</code> (phase hot puis suppression), liée à l'index et au template.", "80%")}

<h3>7.2 Discover</h3>
{fig("12-discover-apache.png", "Discover sur <code>apache-*</code> : histogramme et documents (IP, pays, méthode, URL, code, taille, navigateur).")}
<p>Le filtrage par champ se fait en KQL ; l'équivalent du filtre <code>response : 404</code> du lab est
<code>http.response.status_code : 404</code>.</p>
{fig("13-discover-apache-404.png", "Discover filtré sur les requêtes en erreur 404.")}

<h2 class="pb">8. Tableau de bord du lab</h2>
<p>Les trois visualisations demandées ont été réalisées avec <b>Lens</b> (éditeur recommandé depuis Kibana 8), plus un graphique supplémentaire :</p>
<ul>
<li><b>Visiteurs uniques</b> (Metric) — <i>Unique Count</i> de <code>source.address</code>.</li>
<li><b>Taille moyenne des réponses</b> (Area) — axe Y : <i>Average</i> de <code>http.response.body.bytes</code> ; axe X : <i>Date histogram</i> sur <code>@timestamp</code>.</li>
<li><b>URIs en erreur</b> (Data table) — <i>Terms</i> sur <code>url.original</code> trié par <i>Count</i> décroissant, filtré par <code>NOT http.response.status_code : 200</code> (équivalent du filtre « response is not 200 »).</li>
<li><b>Requêtes par code HTTP dans le temps</b> (barres empilées) — ajout personnel.</li>
</ul>
{fig("15-lens-uris-erreur.png", "Configuration de la table « URIs en erreur » dans Lens (Terms sur <code>url.original</code>, Count, filtre code ≠ 200).")}
{fig("14-dashboard-lab7.png", "Tableau de bord final « Lab 7 — Apache (Logstash) — Syrine Guesmi ».")}

<h2 class="pb">9. Utilisation de Filebeat (module Apache)</h2>
<h3>9.1 Configuration</h3>
<p>Filebeat lit les mêmes fichiers de logs (montés en lecture seule) et envoie directement à Elasticsearch, où les ingest pipelines du module
analysent les lignes. Le module <code>apache</code> est activé par un fichier versionné, équivalent de <code>filebeat modules enable apache</code>.</p>
{code("filebeat/filebeat.yml")}
{code("filebeat/modules.d/apache.yml")}
{fig("19-filebeat-modules-list.png", "<code>filebeat modules list</code> : module <code>apache</code> activé.", "80%")}

<h3>9.2 <code>filebeat setup</code></h3>
<p>Le service <code>filebeat-setup</code> exécute <code>filebeat setup</code> une seule fois avec le superutilisateur (template, ILM, tableaux de bord Kibana,
ingest pipelines du module) ; l'agent Filebeat publie ensuite avec le compte <code>filebeat_internal</code>, limité à la publication.</p>
{fig("20-filebeat-setup.png", "Sortie de <code>filebeat setup</code> : index setup, dashboards et ingest pipelines chargés.")}

<h3>9.3 Discover et tableau de bord Filebeat</h3>
{fig("16-discover-filebeat.png", "Discover sur <code>filebeat-*</code> (événements <code>apache.access</code> et <code>apache.error</code>).")}
{fig("17-dashboard-filebeat-apache.png", "Tableau de bord préconstruit « [Filebeat Apache] Access and error logs ECS » : carte des IP, codes de réponse, top URLs, navigateurs, OS et logs d'erreur.", "88%")}
<p>On y retrouve les éléments décrits dans l'énoncé : la carte du monde (dont la Tunisie), l'évolution des codes de réponse, les principales
URL par code HTTP, la répartition des navigateurs et des systèmes, les logs d'erreur Apache dans le temps et la liste des erreurs
(ici <code>AH01276</code>, listing du répertoire <code>/private/</code> refusé → HTTP 403).</p>

<h2 class="pb">10. Vérification finale</h2>
<p>Le script <code>scripts/verify.sh</code> (<code>make verify</code>) contrôle la santé du cluster, les index, la répartition des codes HTTP et deux règles de sécurité :
le compte de Logstash ne peut pas lire les données (403) et l'accès anonyme est refusé (401).</p>
{fig("21-verify.png", "Cluster <b>green</b>, ~1 200 événements dans chaque chaîne d'ingestion, contrôles de sécurité conformes.")}
<div class="ok"><b>Résultat :</b> les deux chaînes d'ingestion (Logstash et Filebeat) traitent les mêmes logs Apache en temps réel ; les données sont
consultables dans Kibana via Discover et deux tableaux de bord, avec une installation sécurisée et entièrement reproductible
(<code>make clean &amp;&amp; make up</code>).</div>

<h2>11. Difficultés rencontrées et solutions</h2>
<table>
<tr><th style="width:32%">Problème</th><th>Cause et solution</th></tr>
<tr><td>Champs <code>response</code>, <code>bytes</code>, <code>clientip</code> absents</td><td>Logstash 8 active l'ECS par défaut : le pattern produit <code>http.response.status_code</code>, etc. Le pipeline, le template et les visualisations utilisent les noms ECS (tableau de correspondance en tête de <code>apache.conf</code>).</td></tr>
<tr><td><code>filebeat setup --modules apache</code> : « no enabled filesets »</td><td>Avec <code>--modules</code>, les filesets doivent être activés explicitement : ajout de <code>-M apache.access.enabled=true -M apache.error.enabled=true</code>.</td></tr>
<tr><td>Data stream Filebeat en état <i>yellow</i></td><td>Un réplica ne peut pas être alloué sur un nœud unique : <code>setup.template.settings.index.number_of_replicas: 0</code> (et 0 dans le template <code>apache-logs</code>).</td></tr>
<tr><td>Elasticsearch redémarré (exit 137)</td><td>Tué par la limite mémoire du conteneur (1 200 Mo) : avec 512 Mo de heap, ES consomme ~1 Go hors heap compris. Limite portée à 1 536 Mo.</td></tr>
<tr><td>Test <code>logstash -t</code> très lent</td><td>Une seconde JVM Logstash en parallèle saturait la mémoire. Comme dans le lab, le service est arrêté avant le test (<code>make test-pipeline</code>).</td></tr>
<tr><td>Avertissements de dépréciation Logstash</td><td><code>http.host</code> → <code>api.http.host</code>, <code>pipeline.buffer.type: heap</code> explicite, <code>pipeline.ordered: false</code>.</td></tr>
<tr><td>Port 8080 déjà utilisé sur le poste</td><td>Apache publié sur <code>127.0.0.1:8081</code> (variable <code>APACHE_PORT</code>).</td></tr>
<tr><td>Délais d'attente Docker Hub</td><td>Les services utilitaires réutilisent l'image Elasticsearch (qui contient <code>curl</code>) : aucune image supplémentaire à télécharger.</td></tr>
</table>

<h2>12. Conclusion</h2>
<p>Ce lab a permis de mettre en œuvre la chaîne complète de centralisation des logs : collecte (Logstash et Filebeat), transformation
(grok, date, GeoIP, user-agent), stockage indexé dans Elasticsearch et visualisation dans Kibana. Les deux approches sont
complémentaires : Logstash offre un contrôle fin sur le traitement, tandis que le module Filebeat fournit en quelques minutes
un parsing standardisé et des tableaux de bord prêts à l'emploi. L'installation a été réalisée « as code » et sécurisée
(authentification, comptes à moindre privilège, secrets hors du dépôt, rétention ILM) ; elle peut être reproduite à l'identique
sur n'importe quelle machine disposant de Docker.</p>

<h2>Annexe — Installation native APT (Ubuntu), commandes modernisées</h2>
<p>Équivalent des commandes de l'énoncé sans <code>apt-key</code> (déprécié) ; dépôt <code>8.x</code> pour une version maintenue.
<i>Ces commandes sont données à titre de référence : la réalisation ci-dessus utilise Docker Compose.</i></p>
<div class="code"><div class="code-t">Ubuntu 22.04 / 24.04</div><pre>wget -qO - https://artifacts.elastic.co/GPG-KEY-elasticsearch | sudo gpg --dearmor -o /usr/share/keyrings/elastic.gpg
echo "deb [signed-by=/usr/share/keyrings/elastic.gpg] https://artifacts.elastic.co/packages/8.x/apt stable main" \\
  | sudo tee /etc/apt/sources.list.d/elastic-8.x.list
sudo apt-get update
sudo apt-get install elasticsearch=8.19.26 kibana=8.19.26 logstash=1:8.19.26-1 filebeat=8.19.26
sudo apt-mark hold elasticsearch kibana logstash filebeat      # même version sur toute la stack

# Heap réduite : fichier dédié plutôt que modifier jvm.options
printf -- '-Xms512m\\n-Xmx512m\\n' | sudo tee /etc/elasticsearch/jvm.options.d/heap.options

sudo systemctl daemon-reload
sudo systemctl enable --now elasticsearch kibana logstash
sudo usermod -aG adm logstash                                   # lecture de /var/log/apache2</pre></div>
"""
    doc = f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Lab 7 ELK — Syrine Guesmi</title><style>{CSS}</style></head><body>{body}</body></html>'
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(doc, encoding="utf-8")
    footer = ('<div style="font-size:8px;color:#8c959f;width:100%;padding:0 16mm;display:flex;justify-content:space-between">'
              '<span>Lab 7 — Stack ELK · Syrine Guesmi</span>'
              '<span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto(OUT_HTML.as_uri())
        pg.wait_for_load_state("load")
        pg.pdf(path=str(OUT_PDF), format="A4", print_background=True,
               display_header_footer=True, header_template="<div></div>", footer_template=footer,
               margin={"top": "16mm", "bottom": "18mm", "left": "16mm", "right": "16mm"})
        b.close()
    print("wrote", OUT_PDF)


if __name__ == "__main__":
    build()
