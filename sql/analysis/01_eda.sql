
-- =========================================
-- FinRisk Analytics - Initial EDA
-- =========================================

-- 1. Target distribution (eligible installments)
SELECT
    target_label,
    COUNT(*) AS installment_count,
    ROUND(
        100.0 * COUNT(*) / SUM(COUNT(*)) OVER (),
        2
    ) AS percentage
FROM source.prediction_snapshots
WHERE target_label IS NOT NULL
GROUP BY target_label
ORDER BY target_label;


-- 2. Payment status by target
SELECT
    s.target_label,
    CASE
        WHEN p.payment_id IS NULL THEN 'Unpaid'
        ELSE 'Paid'
    END AS payment_status,
    COUNT(*) AS installment_count
FROM source.prediction_snapshots s
JOIN source.installments i
    ON s.installment_id = i.installment_id
LEFT JOIN source.payments p
    ON i.installment_id = p.installment_id
WHERE s.target_label IS NOT NULL
GROUP BY
    s.target_label,
    payment_status
ORDER BY
    s.target_label,
    payment_status;


-- 3. Payment delay analysis
SELECT
    s.target_label,
    COUNT(*) AS paid_installments,
    ROUND(AVG(p.payment_date - s.effective_due_date_at_prediction), 2)
        AS average_delay_days,
    MIN(p.payment_date - s.effective_due_date_at_prediction)
        AS minimum_delay_days,
    MAX(p.payment_date - s.effective_due_date_at_prediction)
        AS maximum_delay_days
FROM source.prediction_snapshots s
JOIN source.payments p
    ON s.installment_id = p.installment_id
WHERE s.target_label IS NOT NULL
GROUP BY s.target_label
ORDER BY s.target_label;


-- 4. Rescheduling analysis
SELECT
    s.target_label,
    CASE
        WHEN EXISTS (
            SELECT 1
            FROM source.installment_reschedules r
            WHERE r.installment_id = s.installment_id
              AND r.recorded_at <= s.prediction_timestamp
        ) THEN 'Before prediction'
        WHEN EXISTS (
            SELECT 1
            FROM source.installment_reschedules r
            WHERE r.installment_id = s.installment_id
              AND r.recorded_at > s.prediction_timestamp
        ) THEN 'After prediction'
        ELSE 'No reschedule'
    END AS reschedule_timing,
    COUNT(*) AS installment_count
FROM source.prediction_snapshots s
WHERE s.target_label IS NOT NULL
GROUP BY s.target_label, reschedule_timing
ORDER BY s.target_label, reschedule_timing;


-- 5. Target distribution by installment due month
SELECT
    DATE_TRUNC(
        'month',
        s.effective_due_date_at_prediction
    )::DATE AS due_month,
    s.target_label,
    COUNT(*) AS installment_count
FROM source.prediction_snapshots s
WHERE s.target_label IS NOT NULL
GROUP BY due_month, s.target_label
ORDER BY due_month, s.target_label;
