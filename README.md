# FOLIO · Order reconciliation

[Open demo](https://vt674-folio-order-warehouse.vercel.app) · [Query one slice](https://vt674-folio-order-warehouse.vercel.app/api/report?status=delivered)

Reduce line charges and split payments separately to avoid multiplying values. Left join to 99,441 orders and keep zero-item orders. Inspect gaps above one cent by status before classifying as losses.

## Rebuild

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), CC BY-NC-SA 4.0. Save the original archive as orders.zip. Derived reports retain the same license.

Use Python 3.12 and place any input ZIP beside pipeline.py or set DATA_DIR to its directory.

```sh
python -m pip install -r requirements-dev.txt
python pipeline.py
python -m unittest -v
python -m http.server 8000 --directory public
```

For a local preview first create public and copy only index.html and report.json into it. The page falls back to the JSON file when the API is unavailable.

## Data flow

Python transforms the inputs into local SQLite tables in work.sqlite and atomically publishes report.json. Each row represents a unique combination of **state status**. The read-only Node endpoint serves the published snapshot and accepts an optional status filter. The web client exports the selection as CSV. Changes in the browser are local.

## Operations

Run the tests before release. If reconciliation fails, retain the previous report and review the source. Deploy only index.html, report.json and api/report.js to Vercel. Batch processing runs separately. Keep raw data and local databases private.

For Azure, upload report.json to an authorized ADLS volume. Import databricks.py as a notebook and supply the source path and an unused Delta destination. It validates the grain and writes an analytical result. Use a unique run path for each invocation. This optional Spark step requires a configured workspace and was not part of the hosted run.
