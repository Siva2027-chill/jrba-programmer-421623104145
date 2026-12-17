# Bugs fixed in billing.py

| # | Function | What goes wrong | Cause in the code | Fix | How I found it |
|---|---|---|---|---|---|
| 1 | round_up_kg | Fractional weights were rounded down. | `int()` truncates the fractional part. | Use `math.ceil()` and retain the minimum of 1 kg. | Focused pytest cases for fractional, sub-1, and whole weights. |
| 2 | chargeable_weight | The smaller of actual and volumetric weight was billed. | The function used `min()` instead of the required higher weight. | Use `max()` before rounding up. | Tests cover volumetric-heavier and actual-heavier parcels. |
| 3 | parse_amount | Comma-formatted amounts such as `Rs 1,250` failed to parse. | `int()` cannot parse the remaining comma. | Remove commas before conversion. | Pytest verifies formatted and plain values. |
| 4 | discount_percent | Exact slab thresholds received no discount. | The comparison used `>` instead of `>=`. | Include the threshold with `>=`. | Pytest checks values immediately below and at each threshold. |
| 5 | add_line | Calls without an explicit list shared invoice lines. | The default list was created once when the function was defined. | Use `None` and create a fresh list per call. | Two calls without `lines` must return independent lists. |
| 6 | invoice_total | The first invoice line was excluded from the subtotal. | The loop started at index 1. | Iterate from index 0 through all lines. | Pytest checks multi-line, one-line, and empty invoices. |
