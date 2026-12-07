FROM node:24-bookworm-slim

RUN apt-get update && apt-get install -y --no-install-recommends openssl \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app/api
COPY package.json package-lock.json ./
COPY prisma ./prisma
RUN npm ci && npm run prisma:generate
COPY tsconfig.json ./
COPY src ./src
RUN npm run build && npm prune --omit=dev
USER node
EXPOSE 3001
CMD ["node", "dist/main.js"]
