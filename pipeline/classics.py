"""Famous combinations from historic master games.

Each game is replayed from move 1 with python-chess, so any mis-remembered move
that makes the game illegal is caught. The puzzle starts at `start_ply` (the
opponent's last move before the combination). We then prove with an exhaustive
search that the solver's line forces mate in the stated number of moves, and
check whether the first move is the only one that does.
Ratings are estimates (marked est in the app): these puzzles were never rated on Lichess.
"""
import json, sys
import chess

GAMES = [
    dict(id="CLOPERA", name="Morphy vs Duke Karl / Count Isouard, Paris 1858 (Opera Game)", est=1500,
         pgn="e4 e5 Nf3 d6 d4 Bg4 dxe5 Bxf3 Qxf3 dxe5 Bc4 Nf6 Qb3 Qe7 Nc3 c6 Bg5 b5 Nxb5 cxb5 Bxb5+ Nbd7 O-O-O Rd8 Rxd7 Rxd7 Rd1 Qe6 Bxd7+ Nxd7 Qb8+ Nxb8 Rd8#",
         start_san="Nxd7", mate=2),
    dict(id="CLLEGAL", name="Legal vs Saint Brie, Paris 1750 (Legal's mate)", est=1300,
         pgn="e4 e5 Nf3 d6 Bc4 Bg4 Nc3 g6 Nxe5 Bxd1 Bxf7+ Ke7 Nd5#",
         start_san="Bxd1", mate=2),
    dict(id="CLRETI", name="Reti vs Tartakower, Vienna 1910", est=1800,
         pgn="e4 c6 d4 d5 Nc3 dxe4 Nxe4 Nf6 Qd3 e5 dxe5 Qa5+ Bd2 Qxe5 O-O-O Nxe4 Qd8+ Kxd8 Bg5+ Kc7 Bd8#",
         start_san="Nxe4", start_from_end=True, mate=3),
    dict(id="CLIMMORTAL", name="Anderssen vs Kieseritzky, London 1851 (Immortal Game)", est=1700,
         pgn="e4 e5 f4 exf4 Bc4 Qh4+ Kf1 b5 Bxb5 Nf6 Nf3 Qh6 d3 Nh5 Nh4 Qg5 Nf5 c6 g4 Nf6 Rg1 cxb5 h4 Qg6 h5 Qg5 Qf3 Ng8 Bxf4 Qf6 Nc3 Bc5 Nd5 Qxb2 Bd6 Bxg1 e5 Qxa1+ Ke2 Na6 Nxg7+ Kd8 Qf6+ Nxf6 Be7#",
         start_san="Na6", mate=3),
    dict(id="CLEVERGREEN", name="Anderssen vs Dufresne, Berlin 1852 (Evergreen Game)", est=2000,
         pgn="e4 e5 Nf3 Nc6 Bc4 Bc5 b4 Bxb4 c3 Ba5 d4 exd4 O-O d3 Qb3 Qf6 e5 Qg6 Re1 Nge7 Ba3 b5 Qxb5 Rb8 Qa4 Bb6 Nbd2 Bb7 Ne4 Qf5 Bxd3 Qh5 Nf6+ gxf6 exf6 Rg8 Rad1 Qxf3 Rxe7+ Nxe7 Qxd7+ Kxd7 Bf5+ Ke8 Bd7+ Kf8 Bxe7#",
         start_san="Nxe7", mate=4),
    dict(id="CLLASKER", name="Edward Lasker vs George Thomas, London 1912 (king hunt)", est=2300,
         pgn="d4 e6 Nf3 f5 Nc3 Nf6 Bg5 Be7 Bxf6 Bxf6 e4 fxe4 Nxe4 b6 Ne5 O-O Bd3 Bb7 Qh5 Qe7 Qxh7+ Kxh7 Nxf6+ Kh6 Neg4+ Kg5 h4+ Kf4 g3+ Kf3 Be2+ Kg2 Rh2+ Kg1 Kd2#",
         start_san="Qe7", mate=8),
    dict(id="CLFISCHER", name="Donald Byrne vs Robert Fischer, New York 1956 (Game of the Century)", est=2200,
         pgn="Nf3 Nf6 c4 g6 Nc3 Bg7 d4 O-O Bf4 d5 Qb3 dxc4 Qxc4 c6 e4 Nbd7 Rd1 Nb6 Qc5 Bg4 Bg5 Na4 Qa3 Nxc3 bxc3 Nxe4 Bxe7 Qb6 Bc4 Nxc3 Bc5 Rfe8+ Kf1 Be6 Bxb6 Bxc4+ Kg1 Ne2+ Kf1 Nxd4+ Kg1 Ne2+ Kf1 Nc3+ Kg1 axb6 Qb4 Ra4 Qxb6 Nxd1 h3 Rxa2 Kh2 Nxf2 Re1 Rxe1 Qd8+ Bf8 Nxe1 Bd5 Nf3 Ne4 Qb8 b5 h4 h5 Ne5 Kg7 Kg1 Bc5+ Kf1 Ng3+ Ke1 Bb4+ Kd1 Bb3+ Kc1 Ne2+ Kb1 Nc3+ Kc1 Rc2#",
         start_san="Kd1", start_from_end=True, mate=4),
]

def forces_mate(b, n, checks_only_after=2):
    """True if side to move can force mate in <= n moves."""
    if n <= 0:
        return False
    moves = list(b.legal_moves)
    if n > checks_only_after:
        moves = [m for m in moves if b.gives_check(m)]
    for m in moves:
        b.push(m)
        if b.is_checkmate():
            b.pop(); return True
        ok = False
        if n > 1 and not b.is_game_over():
            ok = all(_defend(b, d, n - 1, checks_only_after) for d in list(b.legal_moves))
        b.pop()
        if ok:
            return True
    return False

def _defend(b, d, n, c):
    b.push(d)
    r = forces_mate(b, n, c)
    b.pop()
    return r

def build():
    out, log = [], []
    for g in GAMES:
        b = chess.Board()
        sans = g["pgn"].split()
        ucis = []
        for s in sans:
            mv = b.parse_san(s)  # raises if illegal
            ucis.append(mv.uci()); b.push(mv)
        if not b.is_checkmate():
            log.append((g["id"], "game does not end in mate")); continue
        # start index: the opponent move that sets up the combination
        if g.get("start_from_end"):
            k = max(i for i, s in enumerate(sans) if s == g["start_san"])
        else:
            k = sans.index(g["start_san"])
        b2 = chess.Board()
        for u in ucis[:k]:
            b2.push_uci(u)
        fen = b2.fen()
        line = ucis[k:]
        solver_moves = len(line) // 2
        if len(line) % 2 or solver_moves != g["mate"]:
            log.append((g["id"], f"line length {len(line)} vs mate {g['mate']}")); continue
        b2.push_uci(line[0])
        # proof: the given solver line forces mate at every step
        c = 2 if g["mate"] <= 3 else 0
        proof = True
        bb = b2.copy()
        for i in range(1, len(line), 2):
            left = (len(line) - i + 1) // 2
            if not forces_mate(bb, left, c if left > 2 else 2):
                proof = False; break
            bb.push_uci(line[i])
            if i + 1 < len(line):
                bb.push_uci(line[i + 1])
        # uniqueness of first move among mating moves (checks-only search for long mates)
        firsts = []
        for m in list(b2.legal_moves):
            if g["mate"] > 2 and not b2.gives_check(m):
                continue
            b2.push(m)
            win = b2.is_checkmate() or (not b2.is_game_over() and all(_defend(b2, d, g["mate"] - 1, c) for d in list(b2.legal_moves)))
            b2.pop()
            if win:
                firsts.append(b2.san(m))
        log.append((g["id"], f"legal game replay ok; forced mate proof={'ok' if proof else 'FAILED'}; mating first moves={firsts}"))
        if not proof:
            continue
        out.append(dict(id=g["id"], fen=fen, moves=" ".join(line), est=g["est"], name=g["name"], firsts=firsts))
    return out, log

if __name__ == "__main__":
    out, log = build()
    for l in log:
        print(*l)
    json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "classics.json", "w"), indent=1)
