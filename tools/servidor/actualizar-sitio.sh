#!/bin/sh
# Publishes the site on the VPS: copies the latest version that GitHub built and checked (the "publicado" branch).
# Reference copy. The server runs its OWN copy at /home/deploy-gym/actualizar-sitio.sh (admin/CONFIGURACION.md,
# step 5), outside the site folder, so a change in the repository can never change what runs on the server.
# Cron runs it every 2 minutes as the deploy-gym user, the owner of the site folder.
set -e
cd /var/www/gymconsultoresjuridicos
git fetch --quiet origin publicado
NUEVO=$(git rev-parse origin/publicado)
if [ "$(git rev-parse HEAD)" != "$NUEVO" ]; then
  NGINX=$(git diff --name-only HEAD "$NUEVO" -- nginx-redirects.conf)
  git reset --quiet --hard "$NUEVO"
  echo "$(date '+%F %T') publicado $(git rev-parse --short HEAD)"
  # Nginx is never reloaded automatically: an administrator checks the file and applies it by hand.
  if [ -n "$NGINX" ]; then
    echo "$(date '+%F %T') AVISO: cambió nginx-redirects.conf. Como root: nginx -t && systemctl reload nginx"
  fi
fi
