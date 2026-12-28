# Custom Design Windows

**Original:** https://www.customdesignwindows.com/  
**GitHub Pages preview:** https://bare-systems.github.io/custom-design-windows/

This project builds on the **original site's compiled React app**. The original HTML, compiled JavaScript/CSS, and 19 captured images live under `vendor/legacy/`. The coastal stylesheet and responsive Intracoastal hero imagery live under `theme/`.

## Architecture

```text
www.customdesignwindows.com (original)
                |
     scripts/import-original.py
                |
          vendor/legacy/
     original HTML + React JS
      original CSS + 19 photos
                |
       scripts/build-mirror.py
        URLs / routes rebased
                |
              dist/
                |
      GitHub Actions → Pages
                |
bare-systems.github.io/custom-design-windows/
```

The build adjusts absolute paths for the GitHub Pages project preview, rewrites original image URLs to self-hosted asset paths, applies the coastal theme, and generates HTML entries for **all eight original routes**: `/`, `/about`, `/window-treatments`, `/solar-screen-shades`, `/gallery`, `/reviews`, `/custom-window-treatments-faq-fort-lauderdale-`, and `/contact`.

This is a **compiled snapshot**, not the original unminified React source repository. The captured app is faithful in appearance and content but harder to maintain at a component level without obtaining the original source.

## Contact form / Cloudflare API

The original contact form posts a LeadConnector-style payload to `https://backend.leadconnectorhq.com/external-tracking/events`. It includes `formData.first_name`, `email`, `phone`, `contact.service_needed`, and `contact.contact_notes`, as well as tracking metadata. The **original frontend does not verify the HTTP response** before reporting success; email delivery by that service cannot be established from the browser bundle alone.

The GitHub Pages contact form currently uses LeadConnector. A deployed Cloudflare Worker at `worker/` accepts the **same** form payload:

| Method | Route | Behavior |
| --- | --- | --- |
| `GET` | `/api/health` | Public `{"ok":true}` diagnostic |
| `OPTIONS` | `/api/contact` | Browser CORS preflight |
| `POST` | `/api/contact` | Validate original form payload, send via Cloudflare Email Service, return `{"ok":true}` **only on provider acceptance** |

The staged Worker endpoint is `https://custom-design-windows-api.joseph-caruso-pc.workers.dev/api/contact`. The Worker sends to `customdesignwindows1@gmail.com` with the display name **Custom Design Windows** and sets Reply-To to the visitor's email. Invalid input returns 400, a disallowed origin returns 403, missing email configuration returns 503, and an upstream failure returns 502.

The GitHub Actions variable `CONTACT_API_URL` selects the Worker endpoint. It is currently unset, so the form uses the original integration. Cloudflare reported Gmail accepted messages during cutover testing. Confirm that a test notification is visible in the business inbox before enabling the Worker endpoint again. A successful Worker response reflects Cloudflare's acceptance of the submission for sending.

### Worker configuration

`worker/wrangler.toml` contains:

| Binding | Value / purpose |
| --- | --- |
| `CONTACT_TO_EMAIL` | `customdesignwindows1@gmail.com` |
| `CONTACT_FROM_EMAIL` | `custom-design-windows-api@joseph-caruso-pc.workers.dev` — Cloudflare-managed sender |
| `ALLOWED_ORIGINS` | GitHub Pages preview and both production website origins |

The Worker uses Cloudflare's native `[[send_email]]` binding with `destination_address = "customdesignwindows1@gmail.com"`. It needs no email provider API key.

**Cloudflare dashboard setup:**

The business Gmail address is verified under **Compute → Email Service → Email Routing → Destination Addresses**. The `workers.dev` sender can send to verified destinations using the account's Cloudflare-managed address. To redeploy the Worker locally:

```bash
cd worker
npx wrangler login
npx wrangler deploy
```

When `customdesignwindows.com` is managed as a Cloudflare zone, onboard it for Email Sending before using `inquiries@customdesignwindows.com`. To use a branded API endpoint, attach `api.customdesignwindows.com` as a Worker **Custom Domain** and update `CONTACT_API_URL`.

The optional **Deploy contact API Worker (manual)** workflow needs GitHub Actions secrets `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN`. It is deliberately manual-only until configured. Implement bot protection/rate limits before production; CORS alone is not spam protection.

## GitHub Pages CI and manual deployment

The `.github/workflows/pages.yml` workflow runs on every push to `main`, tests the Worker with Node.js 22, builds/tests the faithful mirror for both root and preview paths, and deploys the generated `dist/` artifact to GitHub Pages.

GitHub Actions **repository variables**:

| Variable | Preview default | Production setting |
| --- | --- | --- |
| `SITE_BASE` | `/custom-design-windows/` | `/` |
| `CONTACT_API_URL` | Unset while confirming inbox placement | `https://api.customdesignwindows.com/api/contact` once attached and verified |
| `ALLOW_INDEXING` | `0` | `1` only after domain cutover |

No repository secret is needed for Pages itself.

To build and test locally (Python 3 + Node.js 22):

```bash
python3 scripts/build-mirror.py
python3 scripts/test-mirror.py
node --test worker/index.test.js
```

To publish manually without CI, upload `dist/` to a static host. A production-root build uses `SITE_BASE=/ python3 scripts/build-mirror.py`. The original site can be recaptured through **Actions → Capture original website assets → Run workflow**, or by running `python3 scripts/import-original.py` and committing `vendor/legacy/`.

## Before moving the real domain

1. Compare the eight routes on desktop and mobile with the current live website.
2. Verify contact form delivery on the production origin.
3. Add bot/rate-limit protection; review customer data handling.
4. Add the GitHub Pages custom domain `customdesignwindows.com`, set `SITE_BASE=/`, and change **website** DNS while preserving all existing email MX/SPF/DKIM records.
5. Connect `api.customdesignwindows.com`, set `CONTACT_API_URL`, and then enable search indexing.

**The existing production website, DNS, and business email setup have not been changed.**
