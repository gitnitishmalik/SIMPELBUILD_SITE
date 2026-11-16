# Simpelbuild website concept

One page (`index.html`) with its fonts, images, films and 3D model. Live at https://simpelbuild-site.vercel.app, published by pushing to GitHub (Vercel) or with `npx vercel deploy --prod`.

## Private preview (access gate)

Nobody can load the full page without approval.

- **What a visitor without access sees.** The real hero (the build film and the headline) and, after it, the "Want the full preview?" invitation card. Nothing below the hero is sent to them.
- **Approving people.** Open https://simpelbuild-site.vercel.app/_access/admin and enter the admin key (in `ACCESS-ADMIN-KEY.txt`, which is never published and not in git). Approve, deny or revoke requests there, choose how long access lasts (7 days by default), or create a personal invite link. A waiting visitor is let in by itself once approved, on the device they asked from.
- **Email.** Each request also emails the Netlify account address.
- **Tracing.** Every page is stamped with the approved person's name: a small label in the corner and a comment in the page source.

### How it is built

- `middleware.js` runs on Vercel before every request. It lets through only what the hero needs (the fonts, the hero photo and film, the link-preview picture) and checks the signed session cookie for everything else.
- The list of approvals lives on a small Netlify site, `simpelbuild-preview-gate` (`netlify/edge-functions/access.js`, storage: Netlify Blobs). The middleware passes everything under `/_access/` to it. Visitors never see that address.
- `tools/deploy_gate.py` publishes that Netlify site: the gate, `access-form.html` (for the email) and `teaser.html`, the hero-only copy of the page that it cuts out of `index.html`.

**After changing the hero or the gate, publish the gate again:**

```
python -I tools/deploy_gate.py --draft
```

then promote that deploy (a direct `--prod` deploy has been answering "Forbidden" on this Netlify plan):

```
netlify api restoreSiteDeploy --data '{"site_id":"<id from .gate-site-id>","deploy_id":"<id of the draft deploy>"}'
```

### Settings

- Netlify site: `ACCESS_ADMIN_KEY`, `ACCESS_SECRET`, `GATE_PROXY_KEY`.
- Vercel project: `GATE_PROXY_KEY`, the same value as on Netlify (kept in `VERCEL-GATE-KEY.txt`, never published). Without it the site answers 503 to everything, so it cannot go up unprotected by accident.

### Limits

- An approved visitor's browser still downloads the page, so they can save it. The gate controls who gets in and records who it was.
- The hero-only page still carries the page's styles and scripts, because the hero needs them.
- If the Netlify gate site is down, the Vercel site shows "unavailable" instead of the page.
