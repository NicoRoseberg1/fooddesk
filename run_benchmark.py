"""Runs the section 5 scenario and prints the results table with the expected values.

Usage:  python3 run_benchmark.py
"""
from fooddesk import ledger, production as prod, sales, reports
from fooddesk.core import connect, fmt_paise
from fooddesk.seed import load_master

DAY = "2026-05-10"


def qty(conn, code):
    row = conn.execute("SELECT id FROM item WHERE code = ?", (code,)).fetchone()
    return ledger.balance(conn, row["id"])[0]


def main():
    conn = connect()
    u = load_master(conn)
    prod.record_purchase(conn, u["Production Supervisor"], "SUP_FLOUR", "FLOUR", 60000, 4500, DAY)
    run = prod.production_run(
        conn, u["Production Supervisor"], "MURUKKU200", 1,
        issues={"FLOUR": 40000, "OIL": 10500, "SPICE": 1200},
        packaging={"POUCH": 194, "CARTON": 9}, good=188, damaged=6,
        labour_paise=120000, power_paise=60000, on=DAY)
    oa = sales.create_order(conn, u["Salesman A"], "RETAILER_A", {"MURUKKU200": 150}, DAY)
    sales.approve_order(conn, u["Admin"], oa["order_id"])
    inv = sales.create_invoice(conn, u["Admin"], oa["order_id"], DAY)
    sales.dispatch(conn, u["Admin"], oa["order_id"], DAY)
    ob = sales.create_order(conn, u["Salesman B"], "DIST_B", {"MURUKKU200": 120}, DAY)
    sales.record_receipt(conn, u["Admin"], "RETAILER_A", 400000, DAY)
    rep = reports.monthly(conn, "2026-05-01", "2026-05-31")

    rows = [
        ("Flour closing", f"{qty(conn, 'FLOUR') / 1000:g} kg", "120 kg"),
        ("Oil closing", f"{qty(conn, 'OIL') / 1000:g} L", "19.5 L"),
        ("Pouches closing", str(qty(conn, "POUCH")), "306"),
        ("Finished goods after dispatch", str(qty(conn, "MURUKKU200")), "88 packets"),
        ("Yield variance", f"{[r for r in prod.variance_rows(conn, run['run_id']) if r['code']=='MURUKKU200'][0]['variance_pct']}%", "-6%, flagged"),
        ("Oil variance", f"{[r for r in prod.variance_rows(conn, run['run_id']) if r['code']=='OIL'][0]['variance_pct']}%", "+5%, flagged"),
        ("Retailer A invoice total", fmt_paise(inv["total_paise"]), "Rs 7,875.00"),
        ("Retailer A CGST / SGST", f"{fmt_paise(inv['cgst_paise'])} / {fmt_paise(inv['sgst_paise'])}", "Rs 187.50 each"),
        ("Retailer A outstanding", fmt_paise(sales.outstanding(conn, 1)), "Rs 3,875.00"),
        ("Distributor B shortage", f"{ob['shortages'][0]['short_by']} packets", "32 packets"),
        ("Cost per packet", fmt_paise(run["cost_per_packet_paise"]), "your figure, method stated"),
    ]
    w = max(len(r[0]) for r in rows)
    print(f"{'Check'.ljust(w)}  {'Result'.ljust(22)}  Expected")
    for name, got, exp in rows:
        print(f"{name.ljust(w)}  {got.ljust(22)}  {exp}")
    print(f"\nGST summary for May 2026: {rep['gst_summary']}")


if __name__ == "__main__":
    main()
