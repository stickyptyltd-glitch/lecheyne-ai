# Reverse Proxy GUI (Nginx Proxy Manager)

This guide shows how to manage TLS and reverse proxy via a web UI using Nginx Proxy Manager (NPM) with the provided docker-compose profiles.

## Start the GUI
- From `versions/ver 3/domain_reseller/`:
  - `docker compose -f docker-compose.yml --profile gui up -d`
- Open the UI: `http://<host>:81`
  - First login: `admin@example.com` / `changeme`
  - Immediately change the admin email and password

## Add a Proxy Host
- Go to “Hosts” → “Proxy Hosts” → “Add Proxy Host”
- Domain Names: your `SERVER_NAME` (e.g., `example.com`)
- Forward Hostname / IP: `app`
- Forward Port: `8000`
- Scheme: `http`
- Block Common Exploits: enabled
- Websockets Support: enabled
- Save

## Enable SSL
- Edit the proxy host → “SSL” tab
- Request a new SSL Certificate (Let’s Encrypt)
- Email Address: your notification address
- Enable: “Force SSL”, “HTTP/2 Support”, “HSTS Enabled”
- Save

NPM automatically obtains and renews certificates and updates the proxy.

## Static Files
- The app serves dynamic routes via Gunicorn.
- For better performance, you can add a second location for `/static/` pointing to the app container or a host-mounted directory. With NPM, keep it simple and let the app serve static files, or use the included Nginx container profiles if you prefer splitting static.

## Alternatives
- Use the included TLS compose profile (`make compose-up-tls`) with Certbot volumes and the provided Nginx config files if you prefer not to use NPM.

## Troubleshooting
- DNS: ensure `SERVER_NAME` points to the host’s public IP
- Ports: 80/443 must be open and not used by other services
- Logs: `docker logs -f domain_reseller_npm` and `docker logs -f domain_reseller_app`
- App health: visit `http://<host>:8000` directly (temporarily) to verify upstream
