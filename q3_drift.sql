WITH daily AS (
    SELECT
        model_name,
        CAST(created_at AS date) AS day,
        COUNT(*) AS n,
        COUNT(*) FILTER (WHERE predicted = actual) AS correct,
        PERCENTILE_CONT(0.95)
            WITHIN GROUP (ORDER BY latency_ms) AS p95_latency
    FROM inferences
    GROUP BY model_name, CAST(created_at AS date)
),
metrics AS (
    SELECT
        *,
        100.0 * correct / n AS daily_acc,
        100.0 * SUM(correct) OVER trailing_week
            / SUM(n) OVER trailing_week AS rolling_acc_7d
    FROM daily
    WINDOW trailing_week AS (
        PARTITION BY model_name
        ORDER BY CAST(day AS timestamp)
        RANGE BETWEEN INTERVAL '6 days' PRECEDING AND CURRENT ROW
    )
),
with_previous AS (
    SELECT
        *,
        LAG(daily_acc) OVER (
            PARTITION BY model_name ORDER BY day
        ) AS previous_acc
    FROM metrics
)
SELECT
    model_name,
    day,
    n,
    ROUND(daily_acc, 2) AS daily_acc,
    ROUND(rolling_acc_7d, 2) AS rolling_acc_7d,
    ROUND(daily_acc - previous_acc, 2) AS acc_delta,
    p95_latency,
    CASE
        WHEN previous_acc - daily_acc > 10 THEN 1
        ELSE 0
    END AS drift_flag
FROM with_previous
WHERE n >= 100
ORDER BY model_name, day;