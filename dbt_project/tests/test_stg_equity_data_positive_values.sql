{{ config(severity='error') }}

SELECT *
FROM {{ ref('stg_equity_data') }}
WHERE
    open <= 0 OR
    high <= 0 OR
    low <= 0 OR
    close <= 0 OR
    volume < 0