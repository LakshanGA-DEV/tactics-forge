"""Convert the Lichess puzzle export (lichess_db_puzzle.csv.zst) into data/puzzles.parquet.

Usage: python3 scripts/convert_csv.py path/to/lichess_db_puzzle.csv.zst
Download the file from https://database.lichess.org/#puzzles (CC0).
"""
import sys, pathlib, zstandard
import pyarrow as pa, pyarrow.csv as pv, pyarrow.compute as pc, pyarrow.parquet as pq

ROOT = pathlib.Path(__file__).resolve().parents[1]
out = ROOT / 'data'; out.mkdir(exist_ok=True)
tmp = out / 'puzzles.csv'
with open(sys.argv[1], 'rb') as fi, open(tmp, 'wb') as fo:
    zstandard.ZstdDecompressor().copy_stream(fi, fo)
t = pv.read_csv(tmp, convert_options=pv.ConvertOptions(
    include_columns=["PuzzleId", "FEN", "Moves", "Rating", "RatingDeviation", "Popularity", "NbPlays", "Themes", "GameUrl"],
    column_types={"PuzzleId": pa.string(), "Themes": pa.string(), "GameUrl": pa.string()}))
t = t.append_column("GameId", pc.replace_substring(t["GameUrl"], "https://lichess.org/", "")).drop_columns(["GameUrl"])
t = t.set_column(t.schema.get_field_index("Themes"), "Themes", pc.split_pattern(pc.fill_null(t["Themes"], ""), " "))
pq.write_table(t, out / 'puzzles.parquet')
tmp.unlink()
print(t.num_rows, 'puzzles ->', out / 'puzzles.parquet')
