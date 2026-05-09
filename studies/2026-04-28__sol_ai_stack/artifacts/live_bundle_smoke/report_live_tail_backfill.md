# Live Tail Label Backfill Report

- Live tail source: `/Users/matheusknop/yingflow/studies/2026-04-28__sol_ai_stack/artifacts/live_bundle_smoke/sol_ai_live_tail_manual.csv`
- Kline source: `/Users/matheusknop/yingflow/studies/2026-04-28__sol_ai_stack/artifacts/live_bundle_smoke/bybit_kline_SOLUSDT_5m_30d_live.csv`
- Input rows: `24`
- Rows with labels backfilled: `12`
- Promoted rows written: `12`
- Labeled CSV: `/Users/matheusknop/yingflow/studies/2026-04-28__sol_ai_stack/artifacts/live_bundle_smoke/sol_ai_live_tail_labeled.csv`
- Promoted CSV: `/Users/matheusknop/yingflow/studies/2026-04-28__sol_ai_stack/artifacts/live_bundle_smoke/sol_ai_live_tail_promoted.csv`

## Notes

- Rows only promote when the kline now contains enough future bars to compute the labels.
- This is the bridge between live feature capture and supervised retraining.
