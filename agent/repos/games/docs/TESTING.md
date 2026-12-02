---
up: "[[repos/games]]"
title: "games · TESTING"
source: https://github.com/nitsuah/games/blob/main/docs/TESTING.md
kind: repo-doc
repo: games
---

# Testing the application

The Next.js application and its npm project live in `app/`. Run Node commands from that directory; there is no root-level npm project.

## Requirements

- Node.js 22 (CI currently uses 22.22.1).
- npm and the lockfile in `app/`.

## Local checks

From the repository root:

```sh
cd app
npm ci
npm run lint
npm run type-check
npm run test:ci --if-present
npm run build
```

The `test` script starts Jest in watch mode. Use `test:ci` for non-interactive CI execution; the workflow deliberately treats this script as optional.

## Browser end-to-end tests

CI installs Chromium and its system dependencies before running browser tests. After building the app, start the production server and run Playwright:

```sh
cd app
npx playwright install --with-deps chromium
npm run build
npm start -- -H 0.0.0.0
# In another terminal:
npx wait-on http://localhost:3000 --timeout 60000
npm run test:e2e
```

The journey suite is separate and uses `npm run test:journeys` with its dedicated Playwright configuration.

## Other checks

- `npm run format:check` checks formatting.
- `node scripts/contrast-check.js` runs the color-contrast check used by CI; that workflow step is non-blocking.
- `npm run lighthouse` runs the project's Lighthouse helper. CI also has a separate performance-audit job. Lighthouse is a performance/accessibility audit, not a substitute for unit or E2E correctness tests.

Do not update visual baselines as part of routine test execution. Change them only when an intentional UI change has been reviewed.
