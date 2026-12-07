# website

Static site for this study, built with Vite and TypeScript.

- build/project_data.py writes public/data.json from results/run-1 and claims.json; build/check_projection.py recomputes every field and the data sha256.
- src/: page code (data loading with Retry, preferences, step-through playback, export).
- tools/check_export.py accepts an exported cluster reading only if every value matches data.json.
- UI-SPEC.md, palette.json and design-entry.json record the design.

Commands: `npm ci`, `npm run build` (writes dist/), `npm run check`, `npm run preview` (binds 127.0.0.1). Export check: `python3 tools/check_export.py <export.json>`.
