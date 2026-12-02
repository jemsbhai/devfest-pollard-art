"""Record the artist's commit for a finished run.

Usage: python3 commit.py <run_dir> "<artist name>"
Appends the commit to the run's decision log and updates piece.md.
Nothing is a finished work until this runs.
"""
import json
import sys
from datetime import datetime, timezone

run_dir, artist = sys.argv[1], sys.argv[2]
entry = {
    "final": True,
    "status": "COMMITTED_BY_ARTIST",
    "artist": artist,
    "committed_at": datetime.now(timezone.utc).isoformat(),
}
with open(f"{run_dir}/decision_log.jsonl", "a") as f:
    f.write(json.dumps(entry) + "\n")
piece_path = f"{run_dir}/piece.md"
text = open(piece_path).read()
text = text.replace("AWAITING_ARTIST_COMMIT", f"COMMITTED BY {artist}")
open(piece_path, "w").write(text)
print(f"committed: {run_dir} by {artist}")
