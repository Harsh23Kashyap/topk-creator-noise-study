# Site: Top-K recommendation under Gumbel and Gaussian user noise

Static site for the reproduction and the Gaussian noise extension.

- `npm ci && npm run build` writes `dist/` (index.html, 404.html, data.json).
- `npm run check` compares every projected value in `dist/data.json` back to `claims.json` and `results/eval/poa_eval.json`.
- `python3 website/tools/check_export.py <export.json>`, run from the package root, checks an exported cell against the published data.
- The base path comes from `SITE_BASE` (default `./`).
