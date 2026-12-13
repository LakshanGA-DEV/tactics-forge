"""Add, for each solver step except the last, other moves that also force mate in time (accepted by the app)."""
import json, chess, sys
from classics import _defend
gs = json.load(open('classics.json'))
for g in gs:
    b = chess.Board(g['fen']); ms = g['moves'].split(); b.push_uci(ms[0]); alts = {}
    for i in range(1, len(ms) - 1, 2):
        left = (len(ms) - i + 1) // 2; c = 2 if left <= 3 else 0
        a = []
        for m in list(b.legal_moves):
            if m.uci() == ms[i] or (left > 2 and c == 0 and not b.gives_check(m)): continue
            b.push(m)
            if b.is_checkmate() or (not b.is_game_over() and all(_defend(b, d, left - 1, c) for d in list(b.legal_moves))): a.append(m.uci())
            b.pop()
        if a: alts[str(i)] = a
        b.push_uci(ms[i]); b.push_uci(ms[i + 1])
    g['alts'] = alts
    print(g['id'], alts)
json.dump(gs, open('classics.json', 'w'), indent=1)
