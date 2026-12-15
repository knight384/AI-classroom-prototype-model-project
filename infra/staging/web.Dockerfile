FROM node:24.15.0-bookworm-slim@sha256:4e6b70dd6cbfc88c8157ba19aa3d9f9cce6ba4703576d55459e45efcbc9c5f5d AS build
ENV NEXT_TELEMETRY_DISABLED=1
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --strict-peer-deps
COPY next.config.ts postcss.config.mjs tsconfig.json ./
COPY src ./src
RUN npm run build && npm prune --omit=dev
# Next declares Playwright as an optional peer, so pruning dev packages can retain it.
# Only remove these paths in the disposable build layer before the final COPY.
RUN rm -rf node_modules/@playwright/test node_modules/playwright node_modules/playwright-core \
    node_modules/.bin/playwright node_modules/.bin/playwright-core .next/cache \
    && npm ls --omit=dev --all >/dev/null \
    && node -e "for (const p of ['next', 'react', 'react-dom']) require.resolve(p)"

FROM node:24.15.0-bookworm-slim@sha256:4e6b70dd6cbfc88c8157ba19aa3d9f9cce6ba4703576d55459e45efcbc9c5f5d
WORKDIR /app
ENV NODE_ENV=production NEXT_TELEMETRY_DISABLED=1
COPY --from=build /app/package.json ./package.json
COPY --from=build /app/next.config.ts ./next.config.ts
COPY --from=build /app/node_modules ./node_modules
COPY --from=build --chown=node:node /app/.next ./.next
USER node
CMD ["node", "node_modules/next/dist/bin/next", "start", "-H", "0.0.0.0", "-p", "3000"]