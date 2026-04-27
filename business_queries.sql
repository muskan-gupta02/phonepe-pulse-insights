-- ============================================================
-- PhonePe Pulse – Business Case SQL Queries
-- ============================================================

-- ────────────────────────────────────────────────────────────
-- Q1. Total transaction volume & value per state (latest year)
-- ────────────────────────────────────────────────────────────
SELECT
    state,
    SUM(transaction_count)                      AS total_transactions,
    ROUND(SUM(transaction_amount) / 1e7, 2)     AS total_amount_crore
FROM aggregated_transaction
WHERE year = (SELECT MAX(year) FROM aggregated_transaction)
GROUP BY state
ORDER BY total_transactions DESC;


-- ────────────────────────────────────────────────────────────
-- Q2. Top 10 states by transaction amount (all time)
-- ────────────────────────────────────────────────────────────
SELECT
    state,
    ROUND(SUM(transaction_amount) / 1e9, 2) AS total_amount_billion
FROM aggregated_transaction
GROUP BY state
ORDER BY total_amount_billion DESC
LIMIT 10;


-- ────────────────────────────────────────────────────────────
-- Q3. Quarter-over-quarter growth in transaction count
-- ────────────────────────────────────────────────────────────
SELECT
    year,
    quarter,
    SUM(transaction_count)                                           AS txn_count,
    LAG(SUM(transaction_count)) OVER (ORDER BY year, quarter)       AS prev_txn_count,
    ROUND(
        (SUM(transaction_count) - LAG(SUM(transaction_count)) OVER (ORDER BY year, quarter))
        / NULLIF(LAG(SUM(transaction_count)) OVER (ORDER BY year, quarter), 0) * 100,
    2) AS qoq_growth_pct
FROM aggregated_transaction
GROUP BY year, quarter
ORDER BY year, quarter;


-- ────────────────────────────────────────────────────────────
-- Q4. Most popular payment category by count
-- ────────────────────────────────────────────────────────────
SELECT
    transaction_type,
    SUM(transaction_count)  AS total_count,
    SUM(transaction_amount) AS total_amount
FROM aggregated_transaction
GROUP BY transaction_type
ORDER BY total_count DESC;


-- ────────────────────────────────────────────────────────────
-- Q5. Top 5 mobile brands used on PhonePe per state
-- ────────────────────────────────────────────────────────────
SELECT
    state,
    brand,
    SUM(user_count) AS users
FROM aggregated_user
GROUP BY state, brand
ORDER BY state, users DESC;


-- ────────────────────────────────────────────────────────────
-- Q6. District-level hotspots: highest transaction amount
-- ────────────────────────────────────────────────────────────
SELECT
    state,
    district,
    SUM(transaction_count)                  AS total_count,
    ROUND(SUM(transaction_amount) / 1e7, 2) AS amount_crore
FROM map_transaction
GROUP BY state, district
ORDER BY amount_crore DESC
LIMIT 20;


-- ────────────────────────────────────────────────────────────
-- Q7. Top 10 pincodes by transaction volume
-- ────────────────────────────────────────────────────────────
SELECT
    state,
    entity_name             AS pincode,
    SUM(transaction_count)  AS total_count,
    ROUND(SUM(transaction_amount) / 1e6, 2) AS amount_lakh
FROM top_transaction
WHERE entity_type = 'pincodes'
GROUP BY state, pincode
ORDER BY total_count DESC
LIMIT 10;


-- ────────────────────────────────────────────────────────────
-- Q8. Insurance penetration per state
-- ────────────────────────────────────────────────────────────
SELECT
    ai.state,
    SUM(ai.insurance_count)                      AS total_policies,
    ROUND(SUM(ai.insurance_amount) / 1e7, 2)     AS premium_crore,
    SUM(at2.transaction_count)                   AS total_transactions,
    ROUND(SUM(ai.insurance_count) * 100.0
          / NULLIF(SUM(at2.transaction_count), 0), 4) AS penetration_pct
FROM aggregated_insurance ai
JOIN aggregated_transaction at2
    ON ai.state = at2.state
   AND ai.year  = at2.year
   AND ai.quarter = at2.quarter
GROUP BY ai.state
ORDER BY penetration_pct DESC;


-- ────────────────────────────────────────────────────────────
-- Q9. Year-wise registered user growth
-- ────────────────────────────────────────────────────────────
SELECT
    year,
    SUM(user_count) AS total_registered_users
FROM aggregated_user
GROUP BY year
ORDER BY year;


-- ────────────────────────────────────────────────────────────
-- Q10. Fraud flag heuristic – unusually high single-quarter
--      jumps (> 3× previous quarter) in a state
-- ────────────────────────────────────────────────────────────
WITH quarterly_state AS (
    SELECT
        state, year, quarter,
        SUM(transaction_count) AS txn_count,
        LAG(SUM(transaction_count)) OVER (
            PARTITION BY state ORDER BY year, quarter
        ) AS prev_count
    FROM aggregated_transaction
    GROUP BY state, year, quarter
)
SELECT
    state, year, quarter,
    txn_count,
    prev_count,
    ROUND(txn_count / NULLIF(prev_count, 0), 2) AS growth_ratio
FROM quarterly_state
WHERE txn_count > 3 * COALESCE(prev_count, 0)
  AND prev_count IS NOT NULL
ORDER BY growth_ratio DESC;
