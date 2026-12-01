# website

Static Vite and TypeScript site for this study. Data comes from `claims.json` and the results files through `build/project_data.py`.

- Install and build: `npm ci && npm run build` (writes `dist/`).
- Check: `npm run check` (projection of claims into `data.json`).
- Preview: `npm run preview` (binds 127.0.0.1).
- Export check: `python3 tools/check_export.py <exported.json>`.
- Base path: set `SITE_BASE` before building; the default is `./`.

Design notes: `UI-SPEC.md`, `UNSLOP_REVIEW.md`.
