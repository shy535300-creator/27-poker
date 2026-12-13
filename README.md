# 27 POKER V0.8 — deployment candidate

不可兌現的免費虛擬點數多人撲克測試版。並非 V1.0 正式驗收版本。

## Render (Node, single instance)
- Branch: main
- Build: `npm install --no-audit --no-fund && npm run build`（目前無 lockfile，不能 npm ci）
- Pre-deploy: `npm run db:migrate`（如方案不支援，可留空；啟動亦會建立 schema）
- Start: `npm start`
- Health check: `/healthz`
- Environment: see `.env.example`. Set real secrets in Render only. Use same workspace and region for PostgreSQL and Key Value. `PORT` is supplied by Render.
- Single instance only: PostgreSQL advisory lock prevents parallel game writers. Rolling deployments may fail while old instance holds the lock; do not scale horizontally. Schedule controlled downtime if needed. Redis is used for health check and heartbeat, not cross-instance game replication.
- Production fails startup if required settings are absent. PostgreSQL stores a transactional JSONB state snapshot plus ledger rows; not a fully normalized production ledger. No file fallback in production. No automatic legacy JSON import; back up any existing data before changing versions.
- WebSocket broadcasts game state; actions use HTTP POST. Database/Redis/WebSocket integration requires real deployment verification.

## Local
Node 22 or later; `npm install`; set `ADMIN_PASSWORD` (12+ chars), `npm start`. Dev uses local JSON only if DATABASE_URL is absent. Install dependencies for browser WebSocket connection. Player `/`, admin `/admin`. New accounts start at zero unless WELCOME_CREDITS is set. 100 points = 1 virtual U. Admin login requires username in production.

## Verification
`npm run build` checks syntax; `npm test` checks engine and local HTTP/JSON test paths. No real PostgreSQL or Redis connection test is possible in the current build sandbox. Do not label this as production-ready. Single table tournaments (2–6 players), fixed blinds, prototype art. Multi-table tournaments, full security review, mobile browser and real cross-device verification are not complete.
