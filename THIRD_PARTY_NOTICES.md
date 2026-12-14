# Third-party notices

The original code in this repository is under the [MIT License](LICENSE). The components below are included or loaded by the app and keep their own licenses.

| Component | Where | License |
|---|---|---|
| [cm-chessboard](https://github.com/shaack/cm-chessboard) 8.15.8 by Stefan Haack (the board) | `app/cm-chessboard.js` (unmodified source bundled with esbuild from `scripts/cm-entry.js`), its styles in `app/board.css`, bundled into the offline file | MIT |
| [chess.js](https://github.com/jhlywa/chess.js) 1.0.0 (move rules) | `app/chess.js`, bundled into the offline file | BSD-2-Clause, notice kept at the top of the file |
| cburnett chess pieces by Colin M.L. Burnett (via Wikimedia Commons) | SVG sprite embedded in `app/index.html` (from cm-chessboard's assets, which keep the license note) | CC BY-SA 3.0 |
| [Lichess puzzle database](https://database.lichess.org/#puzzles) | `app/puzzles.json` (5,600 selected puzzles) | CC0 |
| Archivo and Archivo Black fonts | loaded from Google Fonts | SIL Open Font License 1.1 |
| python-chess, pyarrow, NumPy, zstandard, Playwright, esbuild | build and test tools only, not shipped in the app | their own licenses |
