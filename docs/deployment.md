# Deployment

## Local containers

`docker compose up --build` starts the analytics API and Next.js development server without Cloudflare credentials. The Compose setup consumes the checked-in normalized Parquet snapshot. Open the web app at `http://localhost:3000`; the API is available at `http://localhost:8000`.

## Cloudflare edge

The Worker in `infrastructure/cloudflare` accepts GET and POST requests on `/v1/*`, `/health`, and `/ready`. It forwards requests to the `ANALYTICS_ORIGIN` Worker environment variable and adds a request ID and `no-store` response policy. The analytics service must run separately and be reachable at an HTTPS origin. Local Wrangler development may use `http://localhost:8000`.

For local Worker validation, place `ANALYTICS_ORIGIN=http://localhost:8000` in an untracked `.dev.vars` file under `infrastructure/cloudflare`, then run `pnpm --filter @carbonledger/edge-api dev`. For a Worker deployment, set `ANALYTICS_ORIGIN` in that environment and run `pnpm --filter @carbonledger/edge-api deploy` with an authenticated Wrangler session.

The Worker deploys an API gateway only. It does not host the Next.js application or the Python analytics service. Hosting the full application on Workers requires a supported OpenNext deployment, and snapshot/report publication requires R2 configuration. Neither is part of the local Compose deployment.
