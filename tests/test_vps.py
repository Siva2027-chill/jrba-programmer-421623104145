import pytest

import algorithms
import billing
import models
import vps


def test_binary_search_finds_item():
    assert algorithms.binary_search([3, 8, 15, 21], 15) == 2


def test_standard_parcel_charge():
    p = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    assert p.charge() == 100


def test_round_up_kg_rounds_up():
    assert billing.round_up_kg(2.3) == 3


def test_summary_command(capsys):
    assert vps.main(["summary", "data/bookings.csv"]) == 0
    assert "Valid bookings: 11" in capsys.readouterr().out

# ---- my own tests below ----

# ---------- algorithms ----------
def test_binary_search_missing_last_and_empty():
    items = [3, 8, 15, 21, 34, 55]
    assert algorithms.binary_search(items, 55) == 5
    assert algorithms.binary_search(items, 4) == -1
    assert algorithms.binary_search([], 5) == -1


def test_merge_sort_is_stable_and_keeps_input():
    rows = [("VPS1003", "Karur"), ("VPS1001", "Madurai"), ("VPS1002", "Thanjavur"),
            ("VPS1011", "Madurai"), ("VPS1005", "Kumbakonam")]
    original = list(rows)
    result = algorithms.merge_sort(rows, key=lambda r: r[1])
    assert [r[0] for r in result] == ["VPS1003", "VPS1005", "VPS1001", "VPS1011", "VPS1002"]
    assert rows == original


def test_merge_sort_numbers():
    data = [42, 7, 19, 7, 3, 25]
    assert algorithms.merge_sort(data) == [3, 7, 7, 19, 25, 42]
    assert data == [42, 7, 19, 7, 3, 25]


def test_find_duplicates():
    ids = ["VPS1002", "VPS1005", "VPS1002", "VPS1009", "VPS1005", "VPS1002", "VPS1001"]
    assert algorithms.find_duplicates(ids) == ["VPS1002", "VPS1005"]


def test_top_k_heaviest_ties_and_edges():
    p = [("VPS1001", 2.5), ("VPS1003", 12), ("VPS1012", 18.4), ("VPS1013", 12)]
    assert algorithms.top_k_heaviest(p, 3) == ["VPS1012", "VPS1003", "VPS1013"]
    assert algorithms.top_k_heaviest(p, 0) == []
    assert len(algorithms.top_k_heaviest(p, 99)) == 4


def test_shortest_route_cases():
    g = vps.load_roads("data/roads.csv")
    assert algorithms.shortest_route(g, "Tiruchirappalli", "Madurai") == (
        165, ["Tiruchirappalli", "Dindigul", "Madurai"])
    assert algorithms.shortest_route(g, "Madurai", "Ariyalur")[0] == 260
    assert algorithms.shortest_route(g, "Tiruchirappalli", "Rameswaram") == (None, [])
    assert algorithms.shortest_route(g, "Madurai", "Madurai") == (0, ["Madurai"])
    with pytest.raises(ValueError, match="Unknown town: Trichy"):
        algorithms.shortest_route(g, "Trichy", "Madurai")


def test_build_graph_two_way():
    g = algorithms.build_graph([("A", "B", 5)])
    assert g == {"A": {"B": 5}, "B": {"A": 5}}


# ---------- models ----------
# Al-assisted (Copilot), checked by me
@pytest.mark.parametrize("sender, destination", [
    (" ", "Madurai"), ("Kaveri Textiles", "\t"),
])
def test_parcel_rejects_blank_names(sender, destination):
    with pytest.raises(ValueError):
        models.StandardParcel("VPS1001", sender, destination, 1)


def test_express_and_fragile_charges():
    assert models.make_parcel("VPS1002", "K", "T", 0.8, " EXPRESS ").charge() == 90
    f = models.make_parcel("VPS1003", "A", "K", 12, "fragile")
    assert f.charge() == 305
    assert isinstance(f, models.StandardParcel)


@pytest.mark.parametrize("pid, weight", [
    ("VPS12", 5), ("VPS1001", 0), ("VPS1001", 30.5), ("VPS1001", -2),
    ("VPS1001", True), ("VPS1001", "5"),
])
def test_parcel_rejects_bad_input(pid, weight):
    with pytest.raises(ValueError):
        models.StandardParcel(pid, "A", "B", weight)


def test_unknown_service():
    with pytest.raises(ValueError, match="Unknown service: overnight"):
        models.make_parcel("VPS1001", "A", "B", 1, "overnight")


def test_status_flow_and_errors():
    p = models.make_parcel("VPS1001", "A", "B", 2.5, "standard")
    with pytest.raises(models.InvalidStatusError):
        p.mark_returned()
    for _ in range(3):
        p.advance()
    assert p.history == ["BOOKED", "IN_TRANSIT", "OUT_FOR_DELIVERY", "DELIVERED"]
    with pytest.raises(models.InvalidStatusError):
        p.advance()


def test_hub_revenue_status_and_duplicate():
    hub = models.Hub("Trichy")
    hub.add(models.make_parcel("VPS1001", "A", "Madurai", 2.5, "standard"))
    hub.add(models.make_parcel("VPS1002", "B", "Thanjavur", 0.8, "express"))
    hub.add(models.make_parcel("VPS1003", "C", "Karur", 12, "fragile"))
    assert len(hub) == 3 and hub.total_revenue() == 495
    with pytest.raises(ValueError, match="Duplicate parcel id: VPS1002"):
        hub.add(models.make_parcel("VPS1002", "B", "Thanjavur", 1, "express"))
    assert hub.find("VPS9999") is None
    p = hub.find("VPS1002")
    p.advance()
    p.mark_returned()
    assert hub.total_revenue() == 405
    assert hub.count_by_status() == {"BOOKED": 2, "RETURNED": 1}


# ---------- vps ----------
def test_load_bookings_rejected_lines():
    hub, rejected = vps.load_bookings("data/bookings.csv")
    assert len(hub) == 11
    assert [r["line"] for r in rejected] == [5, 9, 10, 12, 13, 18, 20]
    assert hub.find("VPS1003").sender == "Arul Pharma"


def test_export_creates_folder(tmp_path):
    out = tmp_path / "newfolder" / "report.json"
    assert vps.main(["export", "data/bookings.csv", str(out)]) == 0
    import json
    data = json.loads(out.read_text())
    assert data["valid_count"] == 11 and data["total_charge"] == 2085
    assert data["parcels"][0]["parcel_id"] == "VPS1001"


def test_summary_full_output(capsys):
    vps.main(["summary", "data/bookings.csv"])
    assert capsys.readouterr().out.splitlines() == [
        "Valid bookings: 11", "Rejected rows: 7", "Total charge: Rs 2085",
        "By service: express=4, fragile=3, standard=4"]


def test_route_found_and_not_found(capsys):
    assert vps.main(["route", "Tiruchirappalli", "Madurai"]) == 0
    assert capsys.readouterr().out.strip() == "Tiruchirappalli -> Dindigul -> Madurai (165 km)"
    assert vps.main(["route", "Tiruchirappalli", "Rameswaram"]) == 0
    assert "No route from Tiruchirappalli to Rameswaram" in capsys.readouterr().out


def test_cli_errors_go_to_stderr(capsys):
    assert vps.main(["route", "Trichy", "Madurai"]) == 1
    assert "Error: Unknown town: Trichy" in capsys.readouterr().err
    assert vps.main(["summary", "missing.csv"]) == 1
    assert "Error: file not found: missing.csv" in capsys.readouterr().err


# Al-assisted (Copilot), checked by me
@pytest.mark.parametrize("distance", ["-1", "nan", "inf"])
def test_load_roads_rejects_invalid_distances(tmp_path, distance):
    roads = tmp_path / "roads.csv"
    roads.write_text(f"from,to,km\nTown A,Town B,{distance}\n")
    with pytest.raises(ValueError, match="Bad distance on line 2"):
        vps.load_roads(roads)


# Al-assisted (Copilot), checked by me
def test_load_roads_rejects_blank_town(tmp_path):
    roads = tmp_path / "roads.csv"
    roads.write_text("from,to,km\n,Town B,5\n")
    with pytest.raises(ValueError, match="Bad town name on line 2"):
        vps.load_roads(roads)


# ---------- billing: one test per bug ----------
def test_bug1_round_up_kg():
    assert (billing.round_up_kg(2.3), billing.round_up_kg(0.2), billing.round_up_kg(4)) == (3, 1, 4)


def test_bug2_chargeable_weight_uses_higher():
    assert billing.chargeable_weight(2, 40, 30, 20) == 5
    assert billing.chargeable_weight(7.2, 10, 10, 10) == 8


def test_bug3_parse_amount_with_comma():
    assert billing.parse_amount("Rs 1,250") == 1250
    assert billing.parse_amount(" 980 ") == 980


def test_bug4_discount_slab_limits_included():
    assert [billing.discount_percent(x) for x in (4999, 5000, 19999, 20000)] == [0, 5, 5, 10]


def test_bug5_add_line_new_list_each_time():
    billing.add_line("Parcel VPS1001", 100)
    second = billing.add_line("Parcel VPS1002", 90)
    assert second == [{"description": "Parcel VPS1002", "amount": 90}]


def test_bug6_invoice_total_counts_every_line():
    assert billing.invoice_total([{"amount": 3000}, {"amount": 2500}]) == {
        "subtotal": 5500, "discount": 275, "gst": 940, "total": 6165}
    assert billing.invoice_total([{"amount": 4000}])["total"] == 4720
    assert billing.invoice_total([]) == {"subtotal": 0, "discount": 0, "gst": 0, "total": 0}
