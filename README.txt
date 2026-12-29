A Head Rework MIS - Cloudflare Workers deployment

Use a computer with Node.js and a Cloudflare account. Extract the ZIP, open
Terminal in the extracted directory, and run in this order:

  npx wrangler@latest login
  npx wrangler@latest deploy
  npx wrangler@latest d1 execute a-head-rework-mis --remote --file=schema.sql
  npx wrangler@latest secret put REWORK_PASSWORD

Wrangler can provision D1 during deployment. If prompted, accept creating a
D1 database named a-head-rework-mis and activating your workers.dev subdomain.
If Wrangler assigns a different database name, use that name or ID in the
D1 execute command. Keep the DB binding name DB. The site denies access
until you set a shared password of at least 16 characters. Do not commit it.
Use the HTTPS workers.dev URL printed by deploy. Username: rework.

Save a dummy entry on one phone and check the other phone. Open register
views refresh about every four seconds. No offline saving. Export backups
regularly. Restore old JSON only before live entries are added; restore
replaces the shared register. This pilot uses one shared login and stores a
single register snapshot, with a 1 MB save limit. Only use real plant data
if your company permits storage in this external service.
