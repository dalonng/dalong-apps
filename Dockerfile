FROM caddy:2.11.9-alpine
WORKDIR /srv
COPY Caddyfile /etc/caddy/Caddyfile
COPY public/ ./public/
EXPOSE 8080
USER 10001:10001
