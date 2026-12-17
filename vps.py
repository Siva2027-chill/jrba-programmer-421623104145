# AI-assisted (Claude), checked by me
"""Command-line tool for Vaigai Parcel Service."""
import argparse
import csv
import json
import math
import os
import sys

from algorithms import build_graph, shortest_route
from models import SERVICES, Hub, make_parcel

DEFAULT_ROADS = "data/roads.csv"


def load_bookings(path):
    """Return (hub, rejected). Bad rows are rejected with their line number and reason."""
    hub = Hub("Tiruchirappalli")
    rejected = []
    header_seen = False
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        for row in reader:
            line = reader.line_num
            if not header_seen:
                header_seen = True
                continue
            if not row or (len(row) == 1 and not row[0].strip()):
                continue  # empty line: skip, but line numbers keep counting
            row = [cell.strip() for cell in row]
            if len(row) != 5:
                rejected.append({"line": line, "reason": f"Expected 5 values, found {len(row)}"})
                continue
            parcel_id, sender, destination, weight, service = row
            try:
                weight_kg = float(weight)
            except ValueError:
                rejected.append({"line": line, "reason": f"Weight is not a number: {weight!r}"})
                continue
            try:
                hub.add(make_parcel(parcel_id, sender, destination, weight_kg, service))
            except ValueError as err:
                rejected.append({"line": line, "reason": str(err)})
    return hub, rejected


# Al-assisted (Copilot), checked by me
def load_roads(path):
    """Read roads.csv (from,to,km) and return the graph."""
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if not row or not any(c.strip() for c in row):
                continue
            if len(row) != 3:
                raise ValueError(f"Bad road row on line {reader.line_num}")
            a, b, km = (c.strip() for c in row)
            if not a or not b:
                raise ValueError(f"Bad town name on line {reader.line_num}")
            try:
                km = float(km)
            except ValueError:
                raise ValueError(f"Bad distance on line {reader.line_num}") from None
            if not math.isfinite(km) or km < 0:
                raise ValueError(f"Bad distance on line {reader.line_num}")
            rows.append((a, b, int(km) if km.is_integer() else km))
    return build_graph(rows)


def cmd_summary(args):
    hub, rejected = load_bookings(args.bookings)
    counts = {name: 0 for name in SERVICES}
    for p in hub:
        counts[p.service] += 1
    by_service = ", ".join(f"{name}={counts[name]}" for name in sorted(counts))
    print(f"Valid bookings: {len(hub)}")
    print(f"Rejected rows: {len(rejected)}")
    print(f"Total charge: Rs {hub.total_revenue()}")
    print(f"By service: {by_service}")
    return 0


def cmd_export(args):
    hub, rejected = load_bookings(args.bookings)
    folder = os.path.dirname(args.output)
    if folder:
        os.makedirs(folder, exist_ok=True)
    data = {
        "valid_count": len(hub),
        "rejected": rejected,
        "total_charge": hub.total_revenue(),
        "parcels": [p.to_dict() for p in hub],
    }
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"Wrote {args.output} ({len(hub)} parcels)")
    return 0


def cmd_route(args):
    graph = load_roads(args.roads)
    km, path = shortest_route(graph, args.origin, args.destination)
    if km is None:
        print(f"No route from {args.origin} to {args.destination}")
    else:
        print(f"{' -> '.join(path)} ({km} km)")
    return 0


def build_parser():
    parser = argparse.ArgumentParser(prog="vps.py", description="Vaigai Parcel Service tool")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("summary", help="summarise a bookings file")
    p.add_argument("bookings")
    p.set_defaults(func=cmd_summary)

    p = sub.add_parser("export", help="write bookings to a JSON file")
    p.add_argument("bookings")
    p.add_argument("output")
    p.set_defaults(func=cmd_export)

    p = sub.add_parser("route", help="shortest van route between two towns")
    p.add_argument("origin")
    p.add_argument("destination")
    p.add_argument("--roads", default=DEFAULT_ROADS)
    p.set_defaults(func=cmd_route)
    return parser


def main(argv=None):
    try:
        args = build_parser().parse_args(argv)
    except SystemExit as exit_request:  # argparse exits on bad usage / --help
        return exit_request.code if isinstance(exit_request.code, int) else 1
    try:
        return args.func(args)
    except FileNotFoundError as err:
        print(f"Error: file not found: {err.filename}", file=sys.stderr)
        return 1
    except ValueError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1
    except OSError as err:
        print(f"Error: cannot use file: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
