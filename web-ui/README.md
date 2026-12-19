# FinTrack Web — React frontend

A modern animated React/Vite frontend for the existing FinTrack API. The original Streamlit application and Python backend remain available.

**[Open the live React application](https://fintrack-web-six-omega.vercel.app/)**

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

## Vercel deployment

The live React application is deployed as a separate Vercel project (`fintrack-web`). From this directory, use `npx vercel deploy --prod` after linking to that project. Automatic Git deployment is not yet enabled. If configuring it later, use the `main` branch and Root Directory `web-ui`, Vite framework, install command `npm ci`, build command `npm run build`, and output directory `dist`. The included `vercel.json` forwards API calls to the existing Render URL. No secrets are required in the web project.

After deployment, verify the proxy via `/api/health` and `/api/ready`, then test the demo and personal workspace. Free hosting may have cold-start latency. The proxy configuration does not change FastAPI CORS or database access. If the backend URL changes, update the proxy target in the two frontend configuration files.

The React frontend and original Streamlit application are independent interfaces to the same API. Keep the original Streamlit application available.
