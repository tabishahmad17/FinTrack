# FinTrack Web — React frontend preview

A separate animated React/Vite frontend for the existing FinTrack API. This is an additive preview; the Streamlit application, Python backend, database schema, credentials and deployment settings are unchanged.

## Preview

The post-login dashboard uses a compact, light navigation layout with five summary metrics, chart range selection, recent transaction pagination, expense search, and a budget and category overview. Screenshots use fictional data and a mocked personal login, not a real account.

![Landing page](docs/landing.jpg)

![Post-login dashboard, with simulated API response and fictional data](docs/dashboard.jpg)

![Post-login dark mode, with fictional data](docs/dark-dashboard.jpg)

<img src="docs/mobile.jpg" alt="Mobile dashboard" width="360">

## Run locally

Requires Node.js 22.12 or newer.

```bash
cd web-ui
npm ci
npm run dev
```

Open the localhost URL printed by Vite. **Explore demo** works without API access and uses fictional, in-memory records. **Personal workspace** uses the existing Render-hosted FastAPI endpoints. Use your existing registered account. No new database password or email API key is required.

```bash
npm test
npm run build
npx playwright install chromium
npm run test:ui
```

The UI tests intercept API requests and use synthetic data; they do not contact the live database or send real email. For an explicitly installed Chromium browser, set `CHROMIUM_PATH` to its executable.

## Architecture

- React and Vite, Motion animations, Recharts, Lucide icons, custom responsive CSS, light/dark themes.
- Existing API paths are forwarded through the same-origin `/api` proxy in Vite, and the scoped Vercel rewrite.
- Bearer tokens are kept only in React memory, not browser localStorage. Reloading the app requires signing in again. Backend session expiration and access controls remain authoritative.
- Demo data uses browser memory and resets on reload. CSV exports protect against spreadsheet formula injection.
- New frontend provides expense creation, amount editing, deletion confirmation, filters/export, budget management and analytics. The existing API remains the source of personal-workspace statistics.

## Optional separate Vercel deployment

Import the existing repository as a **new** Vercel project (do not replace the Streamlit app or modify the existing Vercel project). Choose the `frontend-redesign` branch, Root Directory `web-ui`, Vite framework, install command `npm ci`, build command `npm run build`, output directory `dist`. The included `vercel.json` forwards API calls to the existing Render URL. No secrets are required in the web project.

Verify the deployed proxy returns `/api/health` and `/api/ready`, then sign in with an existing test account and test expense reads, writes and logout before replacing any production frontend. Free hosting may have cold-start latency. The proxy configuration does not change FastAPI CORS or database access. If the backend URL changes, update the proxy target in the two frontend configuration files.

This branch is a preview, not a production migration. Keep the original Streamlit application running.
