#!/bin/sh
# Sends a realistic mix of HTTP requests (200 / 403 / 404) to the Apache container.
# Clients are simulated behind a reverse proxy with the X-Forwarded-For header
# (Apache's mod_remoteip logs that address), so GeoIP enrichment has public IPs.
set -eu

TARGET="${TARGET:-http://apache}"
COUNT="${COUNT:-200}"
DELAY="${DELAY:-0.3}"

PATHS="/ / / / /index.html /about.html /about.html /products.html /products.html \
/contact.html /api/status.json /assets/style.css /products.html?id=42 \
/private/ /admin /wp-login.php /error /old-page.html /.env /devopssec_down"

# Public resolvers / well-known hosts in different countries (+ Tunisia).
IPS="8.8.8.8 1.1.1.1 9.9.9.9 41.226.22.10 41.229.70.5 81.2.69.142 89.160.20.128 \
175.16.199.10 216.160.83.56 2.125.160.216 195.154.122.1 200.160.2.3 133.242.0.3"

rand() { echo $(( $(od -An -N2 -tu2 /dev/urandom | tr -d ' ') % $1 )); }

pick() { # pick one word at random from a list
  # shellcheck disable=SC2086
  set -- $1
  i=$(( $(rand $#) + 1 ))
  eval "echo \"\${$i}\""
}

user_agent() {
  case $(rand 5) in
    0) echo "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36" ;;
    1) echo "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_6) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Safari/605.1.15" ;;
    2) echo "Mozilla/5.0 (X11; Linux x86_64; rv:133.0) Gecko/20100101 Firefox/133.0" ;;
    3) echo "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1" ;;
    *) echo "curl/8.11.1" ;;
  esac
}

echo "[traffic] $COUNT requests -> $TARGET (delay ${DELAY}s)"
n=0
while [ "$n" -lt "$COUNT" ]; do
  path=$(pick "$PATHS")
  ip=$(pick "$IPS")
  code=$(curl -s -o /dev/null -w '%{http_code}' \
    -H "X-Forwarded-For: $ip" -A "$(user_agent)" \
    -e "https://www.google.com/" "$TARGET$path" || echo 000)
  n=$((n + 1))
  [ $((n % 25)) -eq 0 ] && echo "[traffic] $n/$COUNT (last: $code $path from $ip)"
  sleep "$DELAY"
done
echo "[traffic] done."
