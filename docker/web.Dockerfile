# The web image for development: the Vite dev server. Build context is the project root.
FROM node:24-slim

COPY docker/certs/ /tmp/certs/
COPY docker/install-certs.sh /tmp/install-certs.sh
RUN sh /tmp/install-certs.sh && rm -rf /tmp/certs /tmp/install-certs.sh
ENV NODE_EXTRA_CA_CERTS=/usr/local/share/extra-ca.pem

WORKDIR /app
COPY client/package.json client/package-lock.json ./
RUN npm ci
COPY client/ ./

EXPOSE 5173
CMD ["npm", "run", "dev"]
