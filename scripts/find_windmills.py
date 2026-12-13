"""Scan long discovered-attack puzzles for the windmill pattern and write pipeline/windmill_ids.json."""
import sys, json, pathlib
import numpy as np, pyarrow.parquet as pq, pyarrow.compute as pc
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline'))
from windmill import is_windmill

t = pq.read_table(ROOT / 'data' / 'puzzles.parquet')
r = t['Rating']; t = t.filter(pc.and_(pc.greater_equal(r, 1000), pc.less_equal(r, 2800)))
th = t['Themes']; flat = pc.list_flatten(th).to_numpy(zero_copy_only=False); par = pc.list_parent_indices(th).to_numpy()
disc = np.zeros(t.num_rows, bool); disc[par[np.isin(flat, ['discoveredAttack', 'doubleCheck'])]] = True
long_ = np.zeros(t.num_rows, bool); long_[par[np.isin(flat, ['long', 'veryLong'])]] = True
idx = np.nonzero(disc & long_)[0]
fen, mv, pid = t['FEN'], t['Moves'], t['PuzzleId']
hits = [pid[int(i)].as_py() for i in idx if is_windmill(fen[int(i)].as_py(), mv[int(i)].as_py())]
json.dump(hits, open(ROOT / 'pipeline' / 'windmill_ids.json', 'w'))
print(f'{len(idx)} candidates scanned, {len(hits)} windmills found')
