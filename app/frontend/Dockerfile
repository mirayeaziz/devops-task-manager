# ---- Stage 1: collect static files (keeps final image clean) ----
FROM alpine:3.22 AS build
WORKDIR /site
COPY index.html app.js style.css ./

# ---- Stage 2: unprivileged Nginx (runs as non-root user 101, port 8080) ----
FROM nginxinc/nginx-unprivileged:alpine AS runtime
# Security: patch OS packages (Trivy found CRITICAL CVEs in the older base image)
USER root
RUN apk upgrade --no-cache
USER 101
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /site /usr/share/nginx/html
EXPOSE 8080
HEALTHCHECK --interval=15s --timeout=3s --retries=3 \
  CMD ["wget", "-qO-", "http://127.0.0.1:8080/nginx-health"]
