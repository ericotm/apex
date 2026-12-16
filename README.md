# APEX

Formula 1 results and statistics for every season since 1950: https://ericotm.github.io/apex/

Works on a phone or a computer, can be installed as an app, and opens offline. No account, no tracking.

- **Race data and circuit maps:** [F1DB](https://github.com/f1db/f1db), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Rebuilt automatically after every new F1DB release (`.github/workflows/pages.yml`).
- **Driver photos:** Wikimedia Commons, cropped, with the background removed or faded. Each photo keeps its own licence; photographers and licences are listed in `web/data/faces.json` and on the app's photo credits page.
- **Team logos:** Wikimedia Commons. They are trademarks of their owners.
- **Car drawings and team colours** are our own.

Not affiliated with Formula 1, the FIA or any team.

## How it fits together

| Folder | What |
|---|---|
| `src/` | The screens (template plus script), shared code, a small renderer |
| `web/` | Page shell, styles, pictures, offline copy |
| `tools/build_data.py` | F1DB release to `f1.json` and `maps.json` |
| `tools/check_data.py` | Last check before new data goes live |
| `tools/build_app.py` | Puts everything together in `_site/` |
