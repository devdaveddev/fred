#!/bin/sh
# Start Fred as one service: migrate, run the API privately, serve the website on $PORT.
# If either process exits, the container exits, so the platform restarts it.
set -e

if [ -z "$DATABASE_URL" ]; then
  echo "FATAL: DATABASE_URL is not set. Create a Postgres database and add its connection string as DATABASE_URL." >&2
  exit 1
fi
# On Render the public address is known: use it for links, cookies and OAuth/SSO redirects.
if [ -z "$PUBLIC_URL" ] && [ -n "$RENDER_EXTERNAL_URL" ]; then export PUBLIC_URL="$RENDER_EXTERNAL_URL"; fi
case "$PUBLIC_URL" in https://*) : "${COOKIE_SECURE:=true}"; export COOKIE_SECURE ;; esac
if [ -z "$FRED_SECRET_KEY" ]; then
  echo "WARNING: FRED_SECRET_KEY is not set: connecting Stripe/HubSpot/Slack is disabled until you add one." >&2
fi

cd /app
echo "Running database migrations…"
alembic upgrade head

uvicorn app.main:app --host 127.0.0.1 --port 8000 --proxy-headers --forwarded-allow-ips='*' &
API=$!
cd /web
node server.js &
WEB=$!

# Keep-alive: Render's free plan sleeps a service after 15 minutes without inbound traffic, and GitHub's
# scheduled pings run hours apart. Pinging our own public URL every 10 minutes goes through Render's edge,
# so it counts as traffic. (One always-on service uses ~720 of the free 750 instance hours a month.)
# Set KEEPALIVE=off to disable; KEEPALIVE_URL overrides the address.
KA_URL="${KEEPALIVE_URL:-${RENDER_EXTERNAL_URL:+$RENDER_EXTERNAL_URL/api/health}}"
if [ "${KEEPALIVE:-on}" != "off" ] && [ -n "$KA_URL" ]; then
  echo "Keep-alive: pinging $KA_URL every 10 minutes"
  ( sleep 120
    while true; do
      python -c "import sys,urllib.request as u; u.urlopen(sys.argv[1], timeout=60).read()" "$KA_URL" >/dev/null 2>&1 \
        || echo "keep-alive ping failed" >&2
      sleep 600
    done ) &
fi

trap 'kill $API $WEB 2>/dev/null' TERM INT
# exit as soon as either process stops
while kill -0 $API 2>/dev/null && kill -0 $WEB 2>/dev/null; do sleep 2; done
echo "A process stopped; exiting so the platform restarts the service." >&2
kill $API $WEB 2>/dev/null || true
exit 1
