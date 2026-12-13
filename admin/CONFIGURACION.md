# Configuración única del panel del blog y la publicación automática

Para: Wilson (administrador del sitio). Se hace **una sola vez**. Tiempo estimado: 45 minutos.
Referencias: "GyM_website_blogs.md" §13, documentación de Sveltia CMS (https://sveltiacms.app/docs) y del servicio de inicio de sesión (https://github.com/sveltia/sveltia-cms-auth).

**Qué se comprobó:** el sitio se sirve con **Nginx** (no LiteSpeed), así que está en un **VPS**. No hace falta `.htaccess`. El servidor descarga de GitHub cada versión construida (paso 5).

---

## Paso 1. Servicio de inicio de sesión (Cloudflare, gratis)

El panel `/admin/` necesita un pequeño servicio para el botón "Sign In with GitHub", porque el sitio no está en Netlify.

1. Cree una cuenta gratuita en https://dash.cloudflare.com (si no la tiene).
2. Abra https://deploy.workers.cloudflare.com/?url=https://github.com/sveltia/sveltia-cms-auth (es el botón **Deploy to Cloudflare** de https://github.com/sveltia/sveltia-cms-auth). Siga el asistente:
   - En la pantalla **Set up your application**, Cloudflare crea el repositorio por usted ("A Git repository will be created for you"). Marque **Create private Git repository**, deje **Project name** en `sveltia-cms-auth`, no cambie los demás campos y pulse **Deploy**.
   - **No conecte el repositorio `WebSite_GyM`** (por ejemplo, con "Import a repository"): el servicio quedaría construido con los archivos del sitio y no funcionaría.
3. Al terminar, copie la dirección del servicio. Está en la página **Overview** del Worker, arriba, y tiene esta forma: `https://sveltia-cms-auth.<su-subdominio>.workers.dev`
   Si en su lugar dice **"No URLs enabled"**, vaya a **Settings** → **Domains & Routes** → fila **workers.dev** → **Enable**.

## Paso 2. Aplicación de GitHub

1. En GitHub: foto de perfil → **Settings** → **Developer settings** → **GitHub Apps** → **New GitHub App**.
   (El README de sveltia-cms-auth también trae un enlace que llena este formulario por usted.)
2. Llene:
   - **GitHub App name:** `Panel blog G&M`
   - **Homepage URL:** `https://gymconsultoresjuridicos.com`
   - **Redirect URI** (antes se llamaba "Callback URL"), en la sección "Identifying and authorizing users": la dirección del paso 1 + `/callback`. La del sitio es `https://sveltia-cms-auth.crimson-recipe-401d.workers.dev/callback`. Deje sin marcar "Allow wildcard matching", "Request user authorization (OAuth) during installation" y "Enable Device Flow"; deje marcado "Expire user authorization tokens".
   - **Webhook:** desmarque **Active**.
   - **Repository permissions → Contents:** `Read and write`. (Metadata queda en `Read-only`.)
   - **Where can this GitHub App be installed?** `Only on this account`.
3. Pulse **Create GitHub App**. Copie el **Client ID**, y en **Client secrets** pulse **Generate a new client secret** y cópielo.
4. En el menú de la aplicación, **Install App** → su cuenta → **Only select repositories** → `WebSite_GyM` → **Install**.
5. **Haga pública la aplicación**: **Advanced** → **Make public**. Si queda privada, solo usted (dueño) puede iniciar sesión y las demás personas ven una página 404 de GitHub. Hacerla pública no da acceso a nada: la aplicación sigue instalada solo en `WebSite_GyM` y, para guardar cambios, cada persona debe ser colaboradora del repositorio.
## Paso 3. Conectar los dos

1. En Cloudflare: **Workers & Pages** → `sveltia-cms-auth` → **Settings** → **Variables and Secrets** → agregue:
   - `GITHUB_CLIENT_ID` = el Client ID del paso 2
   - `GITHUB_CLIENT_SECRET` = el secreto del paso 2 (tipo **Secret**)
   - `ALLOWED_DOMAINS` = `gymconsultoresjuridicos.com`
2. Pulse **Deploy**.
3. En el repositorio, `CMS_AUTH_URL` (en `tools/build_site.py`) debe tener la dirección del paso 1. **Ya está hecho para este sitio** (13 de diciembre de 2026): `https://sveltia-cms-auth.crimson-recipe-401d.workers.dev`. Si algún día cambia, edítela y ejecute en la terminal de VS Code (**Terminal → New Terminal**), desde la carpeta del proyecto, `python tools/build_site.py`. Luego haga commit y push. (O pídale a Claude Code que lo haga.)

## Paso 4. Accesos del equipo de mercadeo

1. Cada persona crea una cuenta gratuita en https://github.com y activa la **verificación en dos pasos** (Settings → Password and authentication).
2. En el repositorio: **Settings** → **Collaborators** → **Add people** → su usuario, con permiso **Write**.
3. La persona debe **aceptar la invitación** (correo de GitHub o github.com/notifications). La primera vez que entre a `/admin/`, GitHub le pide **Authorize** para "Panel blog G&M".
4. En una cuenta personal de GitHub todos los colaboradores tienen el mismo permiso (equivale a **Write**): pueden publicar y también cambiar cualquier archivo del repositorio. Para roles distintos (solo lectura, mantenimiento), el repositorio tendría que pasar a una organización gratuita de GitHub.
5. Cuando alguien deje el equipo, quítelo de **Collaborators**: pierde el acceso de inmediato.

## Paso 5. Publicación automática en el VPS (el servidor se actualiza solo)

El firewall de Hostinger (`web-y-tailscale-sin-ssh-publico`) cierra SSH desde internet a propósito, y el servidor también aloja la intranet. Por eso **GitHub no se conecta al servidor**. En su lugar:

- **En GitHub:** el flujo `.github/workflows/build.yml` construye el sitio en cada cambio. Si todo está bien, mueve la rama **`publicado`** a esa versión.
- **En el servidor:** el usuario `deploy-gym`, que solo puede escribir en la carpeta del sitio, revisa esa rama cada 2 minutos y copia lo nuevo. Es una conexión de salida a un repositorio público: no hace falta abrir puertos ni guardar llaves.

Ya hecho el 13 de diciembre de 2026: respaldo en `/root/respaldo-sitio.tgz`, usuario `deploy-gym` creado y dueño de `/var/www/gymconsultoresjuridicos`.

**Desde ahora no use `git pull` como root en la carpeta del sitio**: se encarga `deploy-gym`.

En el servidor (terminal del navegador de hPanel), una línea a la vez:

1. Entrar como `deploy-gym`: `su -s /bin/bash - deploy-gym`
2. Ir a la carpeta: `cd /var/www/gymconsultoresjuridicos`
3. Usar la dirección pública del repositorio: `git remote set-url origin https://github.com/filowil116/WebSite_GyM.git`
4. Comprobar: `git fetch origin publicado` (no debe mostrar errores; la rama existe después del primer flujo en GitHub).
5. Crear el programa: `nano ~/actualizar-sitio.sh`. Pegue el contenido de `tools/servidor/actualizar-sitio.sh` y guarde (**Ctrl+O**, **Enter**, **Ctrl+X**).
6. Hacerlo ejecutable: `chmod 700 ~/actualizar-sitio.sh`
7. Probarlo: `~/actualizar-sitio.sh`. Debe terminar sin errores (si hubo cambios, muestra `publicado <código>`).
8. Programarlo cada 2 minutos: `crontab -e`. Si pregunta por un editor, elija `nano`. Al final agregue esta línea y guarde:

       */2 * * * * /home/deploy-gym/actualizar-sitio.sh >> /home/deploy-gym/publicacion.log 2>&1

9. Salir: `exit`.

Para ver qué se publicó y cuándo: `tail /home/deploy-gym/publicacion.log`.

El programa que corre en el servidor es la copia de `/home/deploy-gym/`, no la del repositorio: un cambio en GitHub nunca cambia lo que se ejecuta en el servidor. Si algún día se modifica `tools/servidor/actualizar-sitio.sh`, actualice a mano la copia del servidor.

## Paso 6. Redirecciones de Nginx

El 13 de diciembre de 2026, `https://gymconsultoresjuridicos.com/abogado-comercial/` respondía con la página 404 por defecto de Nginx, y `/tools/build_site.py` se podía descargar: **`nginx-redirects.conf` no está incluido**.

1. Como root, copia de seguridad del archivo de Nginx: `cp /etc/nginx/sites-enabled/gymconsultoresjuridicos /root/nginx-gym.bak`
2. Ábralo con `nano /etc/nginx/sites-enabled/gymconsultoresjuridicos`. En el primer bloque `server {` (el del puerto 443), debajo de la línea `index index.html;`, agregue:

       include /var/www/gymconsultoresjuridicos/nginx-redirects.conf;

3. Compruebe y aplique: `nginx -t` (debe decir `syntax is ok` y `test is successful`) y luego `systemctl reload nginx`. Si `nginx -t` muestra un error, no recargue: restaure con `cp /root/nginx-gym.bak /etc/nginx/sites-enabled/gymconsultoresjuridicos`.

**Nginx nunca se recarga solo.** Cualquier persona con acceso de escritura al repositorio podría modificar ese archivo, así que un administrador lo revisa y lo aplica. Cuando cambie (por ejemplo, con un 301 nuevo), el registro `publicacion.log` muestra un AVISO. Revise el cambio y repita `nginx -t` y `systemctl reload nginx`.

## Paso 7. Prueba completa (§13.7, punto 9)

1. Entre a `https://gymconsultoresjuridicos.com/admin/` → **Sign In with GitHub**.
2. **Artículos – Laboral** → **New** → llene el formulario con un texto de prueba, deje **Borrador** activado y guarde.
3. Desactive **Borrador**, marque **Revisado por el abogado autor** y guarde. En **Actions** debe correr el flujo; unos 2 minutos después el servidor lo copia (en total, 2–5 minutos).
4. Revise que el artículo aparezca en `/blog/`, en `/blog/laboral/` y en el módulo de la página `/abogado-laboral/`.
5. Bórrelo desde el panel (**Delete**). Tras el siguiente flujo, desaparece del sitio.

> Mientras no haya ningún artículo publicado, el sitio no muestra "Blog" en el menú ni módulos: el borrador de muestra `content/blog/laboral/liquidacion-laboral.md` no aparece en el sitio. Bórrelo cuando ya no lo necesite.

## Vista previa local (Wilson)

- Construir el sitio: `python tools/build_site.py` (requiere `pip install -r requirements.txt`).
- Ver también los borradores, sin tocar el repositorio:
  `python tools/build_site.py C:\ruta\vista-previa --drafts`, copie `css/`, `js/` e `img/` a esa carpeta y sírvala con `python -m http.server`.
- El panel también funciona sin GitHub en su computador: sirva el repositorio en `http://localhost`, abra `/admin/` y elija **Work with Local Repository** (Chrome o Edge).
- **Siempre haga `git pull` antes de empezar y antes de `push`**: el flujo guarda páginas en el repositorio y mercadeo puede haber publicado un artículo.
