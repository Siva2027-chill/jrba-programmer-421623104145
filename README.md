# Vaigai Parcel Service (VPS) tool

Python tool that checks daily bookings, prices parcels, finds shortest van routes and
supports monthly billing. Standard library + pytest only.

## How to run
```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python vps.py summary data/bookings.csv
python -m pytest
python bench.py
```
Run every command from the top folder of the repository.

## Commands of vps.py

| Command | What it does | Exit codes |
|---|---|---|
| `python vps.py summary <bookings.csv>` | Prints valid count, rejected count, total charge and count by service | 0 ok; 1 file not found |
| `python vps.py export <bookings.csv> <output.json>` | Writes valid_count, rejected, total_charge and parcels to a JSON file (creates the folder) | 0 ok; 1 file not found |
| `python vps.py route <from> <to> [--roads <file>]` | Prints the shortest route and km, or "No route from ... to ..." | 0 ok or no route; 1 unknown town / file not found |
