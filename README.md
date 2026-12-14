# Tactics Forge

[![MIT License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

I play chess, and I wanted one place to train tactics properly: every tactical motif, middlegame combinations from real games and endgame tactics, each sorted from standard to hard. I also teach a student, so I wanted something I could share with him that works even when I'm not around.

Tactics Forge is a puzzle trainer with **5,607 rated puzzles (1000 to 2800) across 80 themes**, all from real games in the Lichess database. Every puzzle was checked before it went into the app.

![Home screen](docs/screenshots/home.png)

## What it does

- **Three tracks:** Tactics (53 themes, every Lichess motif and mating pattern plus a windmill category), Middlegame combinations (13 groups, all from games with titled players, plus 7 famous historic combinations) and Endgame tactics (14 groups).
- **Levels:** each theme has 10 levels, sorted by puzzle rating. Tapping a level opens its next unsolved puzzle. A level unlocks when 60% of the one before it is solved (this can be switched off).
- **Hints like chess.com:** first the piece, then an arrow, then the move is played for you. Attempts are unlimited; hints and wrong tries only lower the points.
- **Progress:** points, streaks, an overall puzzle rating and a separate rating for each theme.
- **Mistake review:** puzzles I miss or need help with come back after 1, 3 and 7 days until I solve them clean.
- **Puzzle Rush:** 3 or 5 minutes, puzzles get harder after every solve, three misses end the run.
- **Coach:** ranks my weakest themes, starts a weakness drill, and has an AI chat (on claude.ai) that can see my stats and the current puzzle.
- **Offline file:** one HTML file with everything inside. It works with no internet, so my student can use it anywhere.
- **Move progress between devices** with a copy-and-paste progress code.

| Puzzle with a hint | Themes and difficulty | Phone |
|---|---|---|
| ![Puzzle with a hint](docs/screenshots/puzzle-hint.png) | ![Themes](docs/screenshots/themes.png) | ![Phone](docs/screenshots/mobile.png) |

## How the puzzles were chosen and checked

| Step | What happens |
|---|---|
| Source | The official Lichess export (6.2M puzzles, CC0, December 2026). Lichess generated each puzzle from a real game and checked it with Stockfish. |
| Selection | For each theme, puzzles are spread evenly from 1000 to 2800, preferring well-played and well-rated ones. 90% of the chosen puzzles are in the top quality tier (popularity 85%+, 500+ plays, rating deviation 80 or lower). |
| Middlegame | Every middlegame-combination puzzle comes from a game with at least one titled player; the Super-GM group comes from games between top players. |
| Check 1 | During selection, python-chess replays every move and checks legality, mate length and that mating puzzles really end in checkmate. |
| Check 2 | A separate audit re-checks the finished file: all 5,607 puzzles, theme membership, rating range and order. Result: 0 problems. |
| Windmill | Lichess has no windmill tag, so `pipeline/windmill.py` scans 133,000 lines for a piece that gives repeated discovered checks while capturing. |
| Historic games | Each game (for example Morphy's Opera Game and Fischer's Game of the Century) is replayed from move 1, and an exhaustive search proves the combination is a forced mate with a unique first move. Their ratings are estimates. |

Reports: [selection](reports/selection_report.json) and [audit](reports/audit_report.json).

## How this was built: AI-assisted, human-directed

This project was built **with AI assistance**. Being clear about that matters to me, because I want it to be obvious which parts are my own work.

| Part of the work | Who did it |
|---|---|
| The idea and the requirements: three tracks, 50+ puzzles per theme, ratings from 1000 to 2800, hints like chess.com, unlimited attempts, progress points, a coach, middlegame combinations from real games | Me |
| Choosing the direction, approving the plan, getting the Lichess data, testing the app myself and sharing it with my student | Me |
| Writing the selection pipeline, the verification scripts, the app code, the tests and the first draft of this README | AI-assisted: Claude (Anthropic) |
| The puzzles themselves | The Lichess community and Lichess's Stockfish analysis (CC0 database) |
| Making sure it is correct | Automated checks on every puzzle and 176 browser tests. The project does not rely on trusting the AI's output |

If I rewrite or extend parts of the code myself, I will list them here so it stays clear what is independent work and what was AI-assisted.

## Tech stack

| Layer | Choice | Why |
|---|---|---|
| App | One HTML page with plain JavaScript modules | Simple to host and to bundle into an offline file |
| Board | cm-chessboard draws the board; `app/board.js` handles taps and drags with Pointer Events | MIT-licensed SVG board; one input path for mouse, trackpad and touch |
| Rules | chess.js | Legal moves, checkmate detection and SAN notation |
| Data pipeline | Python, pyarrow, NumPy, python-chess | Reads millions of puzzles quickly and checks every move |
| Storage | `localStorage`, plus the claude.ai artifact database when signed in | Progress survives reloads |
| Tests | Playwright | Solves real puzzles by clicking on the board, like a player would |
| Offline build | esbuild | Bundles the app, libraries and puzzles into one file |

## Run it locally

```bash
cd app
python3 -m http.server 8000      # open http://localhost:8000
```

Or just open `offline/Tactics Forge offline.html` in a browser.

## Rebuild the puzzle set

```bash
pip install -r requirements.txt
python3 scripts/convert_csv.py path/to/lichess_db_puzzle.csv.zst   # from database.lichess.org
python3 scripts/find_windmills.py
cd pipeline
python3 classics.py classics.json && python3 addalts.py           # historic games (optional)
python3 build.py ../data ../build                                  # select and check
python3 audit.py ../build/puzzles.json ../build/audit.json         # independent audit
cp ../build/puzzles.json ../app/
```

## Tests

```bash
pip install -r requirements.txt && playwright install chromium
npm install && npm run offline                       # rebuild the offline file
python3 tests/test_solve_every_theme.py app 1        # solves a puzzle in every theme (92 checks)
python3 tests/test_hints_levels_promotion.py         # wrong moves, hints, underpromotion, unlocks (12)
python3 tests/test_review_rush_flip.py               # mistake review, Puzzle Rush, flip board (14)
python3 tests/test_offline_and_codes.py              # offline file with the network blocked, progress codes (10)
python3 tests/test_short_window.py                   # short laptop, phone and sideways-phone windows: board stays above the menu (19)
python3 tests/test_touch.py                          # emulated phone: finger taps and finger drags, incl. promotion (14)
python3 tests/test_navigation.py                     # levels open puzzles; buttons work even if the host blocks or lower-cases the address (15)
```

Last run: 176 / 176 passed.

## Project layout

```
app/          the app: index.html, board adapter, board and rules libraries, puzzles.json
pipeline/     theme catalogue, selection, windmill detector, historic games, audit
scripts/      convert the Lichess export, find windmill puzzles
offline/      build script and the ready-made offline file
tests/        Playwright tests
reports/      selection and audit results
docs/         screenshots
```

## Limitations

- **No independent engine check.** Each puzzle's single best answer comes from Lichess's own Stockfish analysis. This project re-checks legality and mates, but did not re-run Stockfish on every puzzle.
- **A different winning move counts as wrong** unless it gives checkmate. Lichess keeps only puzzles with one clearly best move, so this is rare.
- **Some rare mating patterns stop below 2800** (for example smothered mate tops out at 2118), because Lichess has no good harder puzzles for them.
- **Desperado and overloading have no category of their own.** They have no clear pattern to detect automatically, so they only appear inside other themes, mostly deflection.
- **The weakness ranking is a simple Elo-style model** per theme. The AI coach's explanations are AI-written and can get chess details wrong.
- **Progress for shared users stays in their browser.** People who open a shared link can't save to the online database, so moving devices needs a progress code.

## License

Original project code is available under the [MIT License](LICENSE). Third-party components keep their own licenses: the cm-chessboard board is MIT, chess.js is BSD-2-Clause, the piece images are CC BY-SA 3.0 and the puzzles are CC0. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

An earlier version used the chessground board (GPL-3.0), and for that version the repository was briefly GPL-3.0. I replaced the board with cm-chessboard so the project could stay MIT like my other repositories.
