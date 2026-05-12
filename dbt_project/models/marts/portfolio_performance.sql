{{ config(materialized='table') }}

WITH price_history AS (
    SELECT
        s.symbol,
        d.date,
        f.close,
        f.daily_return_pct,
        ROW_NUMBER() OVER (PARTITION BY s.symbol ORDER BY d.date) AS day_number
    FROM {{ ref('fact_equity_prices') }} f
    JOIN {{ ref('dim_symbols') }} s ON f.symbol_id = s.symbol_id
    JOIN {{ ref('dim_dates') }} d ON f.date_id = d.date_id
    WHERE d.date >= '2023-01-01'  -- Last year for analysis
),

portfolio_weights AS (
    -- Simulated equal weight portfolio
    SELECT
        symbol,
        1.0 / COUNT(*) OVER () AS weight
    FROM (SELECT DISTINCT symbol FROM price_history)
),

daily_portfolio_returns AS (
    SELECT
        ph.date,
        SUM(ph.daily_return_pct * pw.weight) AS portfolio_return_pct,
        EXP(SUM(LN(1 + ph.daily_return_pct / 100) * pw.weight)) - 1 AS weighted_return
    FROM price_history ph
    JOIN portfolio_weights pw ON ph.symbol = pw.symbol
    GROUP BY ph.date
    ORDER BY ph.date
),

cumulative_returns AS (
    SELECT
        date,
        portfolio_return_pct,
        EXP(SUM(LN(1 + portfolio_return_pct / 100)) OVER (ORDER BY date)) - 1 AS cumulative_return
    FROM daily_portfolio_returns
)

SELECT
    date,
    portfolio_return_pct,
    cumulative_return * 100 AS cumulative_return_pct,
    AVG(portfolio_return_pct) OVER (ORDER BY date ROWS BETWEEN 29 PRECEDING AND CURRENT ROW) AS rolling_30d_avg_return
FROM cumulative_returns
ORDER BY date