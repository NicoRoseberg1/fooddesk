# FoodDesk: order-to-audit engine for a small food manufacturer

Python 3.11+ and SQLite, standard library only. No install step.

## Run

    python3 run_benchmark.py                          # section 5 scenario, results table
    python3 -m unittest discover -s tests -v          # 19 checks, including every section 5 expected value

## Stack and why

SQLite plus a Python service layer. Money and quantities are integers (paise, grams, millilitres,
pieces), so nothing drifts through rounding. A single-file database keeps the demo runnable from
one command, and the schema is ready to move to Postgres later without changes to the logic.

## What is built

| Area | Status |
|---|---|
| Stock ledger: every balance is derived from `stock_move` rows, never overwritten | Built |
| Purchases with supplier records | Built |
| BOM per product, batch-based production runs, components issued and output received | Built |
| Planned vs actual per component and yield, with a 3% tolerance flag | Built |
| Weighted-average costing, overheads per run, cost per packet | Built |
| Order submission, stock check on submit, admin approval with quantity edits | Built |
| Approval refused above available stock | Built |
| GST invoice: CGST+SGST for same-state, IGST otherwise, FY-based numbering | Built |
| Dispatch reduces finished goods at average cost | Built |
| Receipts and outstanding per party | Built |
| Cancellation by credit note; invoices are never deleted | Built |
| Role checks (salesman, admin, production, accountant, owner) | Built in code |
| Audit log of purchases, runs, approvals, edits, invoices, dispatch, receipts | Built |
| Monthly reports: sales register, GST summary, stock summary, purchase register, production variance, receivables; CSV export helper | Built |

## Run the screens

    python3 web/server.py            # then open http://localhost:8000/

- `production.html`: purchase and production run, with planned vs actual flags
- `salesman.html`: phone-sized order entry with live stock
- `admin.html`: approve (with stock check), GST invoice, dispatch, receipts, stock and receivables

The server is a single-user demo over one in-memory database seeded with section 5 data, so
restarting it resets everything.

## Demo video

`demo/FoodDesk-demo.mp4` (about 1 min 45 s, 1280x720) walks through the section 5 scenario on
the real screens, with captions and a final results card taken from `run_benchmark.py`.
Regenerate with:

    python3 web/server.py &                                  # start on port 8000
    python3 demo/capture.py <shots_dir>                      # drives the screens, saves stills
    python3 demo/compose.py <shots_dir> <work_dir>           # builds the video

The video has captions but no voiceover.

## Not built (honest gaps)

- The screens are functional but basic: no visual design pass, no PWA install, no offline mode.
- No login. Roles are enforced in the service functions, but the screens pick the user from a dropdown.
- No PDF invoice rendering and no Excel export. CSV helper exists; PDF is not implemented.
- No offline order capture and sync.
- No e-Invoice or e-Way Bill mock, no Tally export, no Tamil interface (all stretch goals).
- Partial dispatch and returns are not implemented.
- Batch and expiry tracking not implemented.

## Assumptions (section 1 says to write these down)

1. Opening stock valuation: flour at the given Rs 42/kg; oil at the BOM rate Rs 140/L; spice mix at
   the BOM rate Rs 200/kg; pouches and cartons at their BOM rates. Opening finished goods (50 packets)
   at Rs 30.00 each. The spec gives no value for oil, spice, packaging or finished goods opening stock.
2. Costing method: weighted average, recalculated on each receipt. FIFO would give a different
   flour issue cost (Rs 42 for the first 40 kg, not Rs 43.125).
3. Overheads (labour Rs 1,200, power and gas Rs 600) are charged in full to the run and spread over
   good packets. This is one run only, so no monthly allocation is needed here.
4. Pouch rule: each good or damaged packet consumes one pouch, so pouches used must equal good + damaged.
5. Carton planned consumption is 10 per batch (from the BOM). The run used 9, which is flagged as
   -10% under the same 3% tolerance. The spec does not say whether cartons should be flagged; I
   flag every component consistently.
6. GST is 5% on the taxable value of the whole invoice, rounded half-up to paise. Factory is in
   Tamil Nadu (state code 33).
7. Customer and supplier GSTINs are invented dummy values in the right format.
8. Price list is one price per product; customer-specific schemes are not modelled.
9. Distributor B's order is not approved and so not invoiced. The IGST figure is computed and tested
   for the case where it is invoiced.

## Benchmark results (section 5)

Output from `python3 run_benchmark.py`:

    Flour closing                  120 kg                  120 kg
    Oil closing                    19.5 L                  19.5 L
    Pouches closing                306                     306
    Finished goods after dispatch  88                      88 packets
    Yield variance                 -6.0%                   -6%, flagged
    Oil variance                   5.0%                    +5%, flagged
    Retailer A invoice total       Rs 7,875.00             Rs 7,875.00
    Retailer A CGST / SGST         Rs 187.50 / Rs 187.50   Rs 187.50 each
    Retailer A outstanding         Rs 3,875.00             Rs 3,875.00
    Distributor B shortage         32 packets              32 packets
    Cost per packet                Rs 31.14                your figure, method stated

Cost per packet: materials Rs 4,055.00 (flour Rs 1,725.00, oil Rs 1,470.00, spice Rs 240.00,
pouches Rs 485.00, cartons Rs 135.00) plus overhead Rs 1,800.00 = Rs 5,855.00, divided by 188 good
packets = Rs 31.14.

## Layout

    fooddesk/core.py         integer money, schema
    fooddesk/ledger.py       stock ledger, weighted-average issue costing
    fooddesk/production.py   purchases, BOM production runs, variance, audit log
    fooddesk/sales.py        orders, stock check, GST invoices, dispatch, receipts, credit notes
    fooddesk/reports.py      monthly reports and CSV export
    fooddesk/seed.py         section 5 master data and opening balances
    tests/test_benchmark.py  section 5 as automated checks plus permission checks
    run_benchmark.py         prints the benchmark results table
