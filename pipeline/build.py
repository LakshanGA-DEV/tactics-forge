"""Select, verify and package puzzles from the Lichess puzzle database.

Usage: python3 build.py <input dir with *.parquet or lichess_db_puzzle.csv[.zst]> <out dir>
"""
import sys, os, glob, json, io, csv, time
import numpy as np
import pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
import chess
from categories import CATEGORIES, MASTER

LO, HI = 1000, 2800
COLS = ["PuzzleId", "GameId", "FEN", "Moves", "Rating", "RatingDeviation", "Popularity", "NbPlays", "Themes"]


def load(src):
    files = sorted(glob.glob(os.path.join(src, "*.parquet")))
    if files:
        tabs = []
        for f in files:
            t = pq.read_table(f, columns=COLS)
            r = t["Rating"]
            t = t.filter(pc.and_(pc.greater_equal(r, LO), pc.less_equal(r, HI)))
            tabs.append(t)
            print("read", f, t.num_rows, flush=True)
        return pa.concat_tables(tabs).combine_chunks()
    # Lichess CSV export (themes are space separated)
    f = (glob.glob(os.path.join(src, "*.csv.zst")) + glob.glob(os.path.join(src, "*.csv")))[0]
    if f.endswith(".zst"):
        import zstandard
        fh = io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(open(f, "rb")), encoding="utf-8")
    else:
        fh = open(f, encoding="utf-8")
    rows = {c: [] for c in COLS}
    for rec in csv.DictReader(fh):
        rt = int(rec["Rating"])
        if not LO <= rt <= HI:
            continue
        for c in COLS:
            v = rec.get(c, "")
            if c == "Themes":
                v = v.split()
            elif c in ("Rating", "RatingDeviation", "Popularity", "NbPlays"):
                v = int(v)
            elif c == "GameId":
                v = rec["GameUrl"].replace("https://lichess.org/", "")
            rows[c].append(v)
    return pa.table(rows)


def tag_masks(t):
    th = t["Themes"]
    flat = pc.list_flatten(th).to_numpy(zero_copy_only=False)
    parent = pc.list_parent_indices(th).to_numpy()
    n = t.num_rows
    masks = {}
    for tag in np.unique(flat):
        m = np.zeros(n, bool)
        m[parent[flat == tag]] = True
        masks[str(tag)] = m
    return masks


def verify(fen, moves, themes):
    """Return None if the puzzle checks out, else a reason string."""
    try:
        b = chess.Board(fen)
    except ValueError:
        return "bad FEN"
    if not b.is_valid():
        return "invalid position"
    ms = moves.split()
    if len(ms) < 2 or len(ms) % 2:
        return "odd move count"
    for i, u in enumerate(ms):
        try:
            mv = chess.Move.from_uci(u)
        except ValueError:
            return "bad move text"
        if mv not in b.legal_moves:
            return f"illegal move {i}"
        b.push(mv)
    solver_moves = len(ms) // 2
    if "mate" in themes:
        if not b.is_checkmate():
            return "mate theme but no mate"
        for k in range(1, 5):
            if f"mateIn{k}" in themes and solver_moves != k:
                return "mate length mismatch"
        if "mateIn5" in themes and solver_moves < 5:
            return "mate length mismatch"
    return None


def main(src, out):
    t0 = time.time()
    t = load(src)
    n = t.num_rows
    print("rows in range", n, flush=True)
    rating = t["Rating"].to_numpy().astype(np.int32)
    rd = t["RatingDeviation"].to_numpy().astype(np.int32)
    pop = t["Popularity"].to_numpy().astype(np.int32)
    plays = t["NbPlays"].to_numpy().astype(np.int64)
    masks = tag_masks(t)
    wpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "windmill_ids.json")
    wset = set(json.load(open(wpath))) if os.path.exists(wpath) else set()
    if wset:
        masks["windmill"] = pc.is_in(t["PuzzleId"], value_set=pa.array(sorted(wset))).to_numpy(zero_copy_only=False)
    zero = np.zeros(n, bool)
    base = (rd <= 110) & (pop >= 50) & (plays >= 20)
    tier = np.full(n, 3, np.int32)
    tier[(pop >= 70) & (plays >= 50) & (rd <= 100)] = 2
    tier[(pop >= 80) & (plays >= 200) & (rd <= 90)] = 1
    tier[(pop >= 85) & (plays >= 500) & (rd <= 80)] = 0
    master = zero.copy()
    for m in MASTER:
        master |= masks.get(m, zero)

    col = {c: t[c] for c in ("PuzzleId", "GameId", "FEN", "Moves", "Themes")}
    used = set()
    puzzles, cats, report = {}, [], []

    for c in CATEGORIES:
        m = base.copy()
        for tag in c["all"]:
            m &= masks.get(tag, zero)
        if c["any"]:
            a = zero.copy()
            for tag in c["any"]:
                a |= masks.get(tag, zero)
            m &= a
        cand = np.nonzero(m)[0]
        total = int(cand.size)
        median_all = int(np.median(rating[cand])) if total else None
        pref = master[cand] if c["prefer"] else np.zeros(cand.size, bool)
        # quality cost: lower is better
        cost = tier[cand] * 45 + np.where(pref | (not c["prefer"]), 0, 70) - np.minimum(plays[cand], 20000) / 2000.0
        # reduce: per 25-point bin keep the 40 best
        order = np.lexsort((cost, rating[cand] // 25))
        keep, last, cnt = [], -1, 0
        for i in order:
            bkt = rating[cand[i]] // 25
            if bkt != last:
                last, cnt = bkt, 0
            if cnt < 40:
                keep.append(i)
                cnt += 1
        keep = np.array(keep, int)
        cand, cost = cand[keep], cost[keep]
        if cand.size == 0:
            report.append(dict(key=c["key"], name=c["name"], available=0, chosen=0))
            continue
        good = cand[tier[cand] <= 2] if np.any(tier[cand] <= 2) else cand
        lo = max(LO, int(np.percentile(rating[good], 1)))
        hi = min(HI, int(np.percentile(rating[good], 99)))
        targets = np.linspace(lo, hi, c["n"])
        taken = np.zeros(cand.size, bool)
        cid = [col["PuzzleId"][int(r)].as_py() for r in cand]
        # a puzzle already used in another category costs extra, so repeats happen only when nothing close exists
        cost = cost + np.array([150 if p in used else 0 for p in cid])
        chosen, rejected = [], {}
        for tg in targets:
            while True:
                score = np.abs(rating[cand] - tg) + cost
                score[taken] = 1e9
                j = int(np.argmin(score))
                if score[j] >= 1e9:
                    break
                taken[j] = True
                row = int(cand[j])
                th = col["Themes"][row].as_py()
                why = verify(col["FEN"][row].as_py(), col["Moves"][row].as_py(), th)
                if why:
                    rejected[why] = rejected.get(why, 0) + 1
                    continue
                chosen.append(row)
                break
        chosen.sort(key=lambda r: rating[r])
        keys = []
        for row in chosen:
            pid = col["PuzzleId"][row].as_py()
            used.add(pid)
            th = col["Themes"][row].as_py()
            if pid in wset and "windmill" not in th:
                th = th + ["windmill"]
            src = next((s for s in ("superGM", "masterVsMaster", "master") if s in th), "online")
            puzzles[pid] = [col["FEN"][row].as_py(), col["Moves"][row].as_py(), int(rating[row]),
                            " ".join(th), col["GameId"][row].as_py(), src]
            keys.append(pid)
        rs = rating[chosen] if chosen else np.array([0])
        cats.append(dict(section=c["section"], key=c["key"], name=c["name"], blurb=c["blurb"],
                         median=median_all, pool=total, ids=keys))
        report.append(dict(key=c["key"], name=c["name"], available=total, chosen=len(keys), target=c["n"],
                           min=int(rs.min()), max=int(rs.max()), median_pool=median_all,
                           master=sum(1 for k in keys if puzzles[k][5] != "online"), rejected=rejected))
        print(f'{c["key"]:22} pool={total:7} chosen={len(keys):3}/{c["n"]} {int(rs.min())}-{int(rs.max())} rej={rejected}', flush=True)

    # historic master-game combinations (replayed and proved by classics.py)
    cpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "classics.json")
    if os.path.exists(cpath):
        cl = sorted(json.load(open(cpath)), key=lambda g: g["est"])
        for g in cl:
            puzzles[g["id"]] = [g["fen"], g["moves"], g["est"], "middlegame mate sacrifice classic", "", "classic", g["name"], g.get("alts", {})]
        at = next(i for i, c in enumerate(cats) if c["section"] == "middlegame")
        cats.insert(at, dict(section="middlegame", key="mg_classics", name="Legendary combinations",
                             blurb="Famous combinations from historic master games, replayed move by move and proved as forced mates.",
                             median=int(np.median([g["est"] for g in cl])), pool=len(cl), ids=[g["id"] for g in cl]))
        report.append(dict(key="mg_classics", chosen=len(cl), note="ratings are estimates"))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "puzzles.json"), "w") as f:
        json.dump(dict(built=time.strftime("%Y-%m-%d"), source="Lichess puzzle database (CC0)", cats=cats, p=puzzles),
                  f, separators=(",", ":"))
    with open(os.path.join(out, "report.json"), "w") as f:
        json.dump(report, f, indent=1)
    print("done", len(puzzles), "puzzles", round(time.time() - t0), "s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
