FROM node:24-bookworm-slim AS base

RUN apt-get update && apt-get install -y --no-install-recommends openssl \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app/api

FROM base AS build
COPY package.json package-lock.json ./
COPY prisma ./prisma
RUN npm ci && npm run prisma:generate
COPY tsconfig.json ./
COPY src ./src
RUN npm run build

FROM build AS tools
COPY scripts ./scripts
COPY test ./test
USER node

FROM build AS production-deps
RUN npm prune --omit=dev --omit=optional --ignore-scripts \
    && test ! -d node_modules/prisma \
    && test -f node_modules/.prisma/client/index.js

FROM base AS runtime
ENV NODE_ENV=production
COPY --from=production-deps /app/api/node_modules ./node_modules
COPY --from=build /app/api/dist ./dist
USER node
EXPOSE 3001
CMD ["node", "dist/main.js"]
