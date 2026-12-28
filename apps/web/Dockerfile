FROM node:22-alpine AS build
ENV PNPM_HOME=/pnpm
ENV PATH=$PNPM_HOME:$PATH
RUN corepack enable
WORKDIR /app

# Dependencies first: they change less often than the code.
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
RUN --mount=type=cache,id=pnpm-store,target=/pnpm/store \
  pnpm install --frozen-lockfile --prefer-offline

COPY . .
RUN NODE_ENV=production pnpm build

FROM node:22-alpine
WORKDIR /app
ENV NODE_ENV=production
COPY --from=build --chown=node:node /app/.output ./.output
USER node
EXPOSE 3000
# Needs API_URL, the address of the API as seen from this container, and the Clerk
# keys: CLERK_PUBLISHABLE_KEY and CLERK_SECRET_KEY.
CMD ["node", ".output/server/index.mjs"]
