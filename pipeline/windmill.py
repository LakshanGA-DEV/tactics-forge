"""Find windmill puzzles: the solver gives 2+ discovered checks by moving the same piece,
with at least one of those moves a capture (the classic 'windmill' grinding pattern)."""
import chess

def is_windmill(fen, moves):
    b = chess.Board(fen); ms = moves.split()
    b.push_uci(ms[0])
    disc = {}  # piece id (tracked by square path) -> [count, captures]
    track = {}  # current square -> piece key
    key = 0
    for i in range(1, len(ms)):
        m = chess.Move.from_uci(ms[i])
        solver = i % 2 == 1
        if solver:
            if m.from_square not in track:
                key += 1; track[m.from_square] = key
            pk = track.pop(m.from_square)
            cap = b.is_capture(m)
            b.push(m)
            if b.is_check():
                checkers = b.checkers()
                if m.to_square not in checkers or len(checkers) > 1:  # discovered (or double) check
                    c = disc.setdefault(pk, [0, 0]); c[0] += 1; c[1] += cap
            track[m.to_square] = pk
        else:
            track.pop(m.to_square, None)
            b.push(m)
    return any(n >= 2 and caps >= 1 for n, caps in disc.values())
