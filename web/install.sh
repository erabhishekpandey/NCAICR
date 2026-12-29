#!/usr/bin/env bash
# Install or update the site on PythonAnywhere, or on another Linux server.
# Usage: bash install.sh yourname.pythonanywhere.com
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -f .env ]; then
  host="${1:?Give the website address, for example: bash install.sh yourname.pythonanywhere.com}"
  (
    umask 077
    {
      echo "SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_urlsafe(50))')"
      echo "ALLOWED_HOSTS=$host"
      case "$host" in *.pythonanywhere.com) echo "CLIENT_IP_HEADER=X-Real-IP" ;; esac
      echo "ANTHROPIC_API_KEY="
    } > .env
  )
fi

[ -d venv ] || python3 -m venv venv
venv/bin/pip install --quiet --no-cache-dir -r requirements.txt
venv/bin/python manage.py collectstatic --noinput
venv/bin/python manage.py setup_site
if ! venv/bin/python manage.py has_owner; then
  echo "Now choose the username and password for the first owner login."
  venv/bin/python manage.py createsuperuser
fi

cat <<EOF

Installed. On the PythonAnywhere Web tab, set:
  Virtualenv:  $PWD/venv
and replace everything in the WSGI configuration file with:

import sys
sys.path.insert(0, "$PWD")
from ncaicr.wsgi import application

Then press Reload.
EOF
