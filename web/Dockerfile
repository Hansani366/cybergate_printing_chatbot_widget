# React web app (Vite). Build context: the repo root.
# Stage 1 builds the static files. Stage 2 serves them with Nginx.
FROM node:24-alpine AS build
WORKDIR /app
COPY web/package.json web/package-lock.json ./
RUN npm ci
COPY web/ ./
RUN npm run build

FROM nginx:1.29-alpine
# The Nginx image fills ${WIDGET_ALLOWED_ORIGINS} into the template when the container starts.
# Only variables that exist in the environment are filled. So $uri and other Nginx variables stay.
COPY web/nginx.conf.template /etc/nginx/templates/default.conf.template
COPY --from=build /app/dist /usr/share/nginx/html
# Sites that may show the widget (/embed) in an iframe. docker-compose.yml can change it.
ENV WIDGET_ALLOWED_ORIGINS="https://cybergate.lk https://www.cybergate.lk"
EXPOSE 80
