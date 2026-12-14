# Third-party notices

This repository is licensed under the [GNU General Public License v3.0 or later](LICENSE), matching the chessground board it uses. The components below are included or loaded by the app and keep their own licenses.

| Component | Where | License |
|---|---|---|
| [chessground](https://github.com/lichess-org/chessground) 9.1.1 (the board) | `app/chessground.js`, bundled into the offline file | GPL-3.0-or-later. Same license as this repository, full text in [LICENSE](LICENSE). Unmodified build from the npm package; source at the link. |
| [chess.js](https://github.com/jhlywa/chess.js) 1.0.0 (move rules) | `app/chess.js`, bundled into the offline file | BSD-2-Clause, notice kept at the top of the file |
| cburnett chess pieces by Colin M.L. Burnett | embedded in `app/cg.css` (from chessground's assets) | CC BY-SA 3.0 |
| [Lichess puzzle database](https://database.lichess.org/#puzzles) | `app/puzzles.json` (5,600 selected puzzles) | CC0 |
| Archivo and Archivo Black fonts | loaded from Google Fonts | SIL Open Font License 1.1 |
| python-chess, pyarrow, NumPy, zstandard, Playwright, esbuild | build and test tools only, not shipped in the app | their own licenses |
