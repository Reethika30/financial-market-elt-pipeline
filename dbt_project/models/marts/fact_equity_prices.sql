{{ config(materialized='table') }}

SELECT
    ROW_NUMBER() OVER (ORDER BY ed.symbol, ed.date) AS price_id,
    s.symbol_id,
    d.date_id,
    ed.open,
    ed.high,
    ed.low,
    ed.close,
    ed.volume,
    (ed.close - ed.open) / ed.open * 100 AS daily_return_pct,
    ed.extracted_at,
    CURRENT_TIMESTAMP AS created_at
FROM {{ ref('int_equity_data_cleaned') }} ed
JOIN {{ ref('dim_symbols') }} s ON ed.symbol = s.symbol
JOIN {{ ref('dim_dates') }} d ON ed.date = d.date