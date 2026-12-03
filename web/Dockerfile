# Next.js web app as a standalone server. Build context: the repo root.
FROM node:24-alpine AS build
WORKDIR /app
ENV NEXT_TELEMETRY_DISABLED=1
COPY web/package.json web/package-lock.json ./
RUN npm ci
COPY web/ ./
# Sites that may show the widget in an iframe. It is fixed at build time.
ARG WIDGET_ALLOWED_ORIGINS="https://cybergate.lk https://www.cybergate.lk"
ENV WIDGET_ALLOWED_ORIGINS=$WIDGET_ALLOWED_ORIGINS
RUN npm run build

FROM node:24-alpine
WORKDIR /app
ENV NODE_ENV=production NEXT_TELEMETRY_DISABLED=1 PORT=3000 HOSTNAME=0.0.0.0
RUN addgroup -g 10001 app && adduser -D -u 10001 -G app app
COPY --from=build --chown=app:app /app/.next/standalone ./
COPY --from=build --chown=app:app /app/.next/static ./.next/static
COPY --from=build --chown=app:app /app/public ./public
USER app
EXPOSE 3000
CMD ["node", "server.js"]
