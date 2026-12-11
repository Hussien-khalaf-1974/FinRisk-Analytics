
-- =========================================
-- FinRisk Analytics
-- Source Database Schema - MVP
-- =========================================

-- 1. CUSTOMERS
CREATE TABLE IF NOT EXISTS source.customers (
    customer_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_code VARCHAR(30) NOT NULL UNIQUE,
    registration_date DATE NOT NULL
);

-- 2. MONEY CIRCLES
CREATE TABLE IF NOT EXISTS source.money_circles (
    circle_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    circle_code VARCHAR(30) NOT NULL UNIQUE,
    start_date DATE NOT NULL,
    duration_months SMALLINT NOT NULL CHECK (duration_months > 0),
    member_count SMALLINT NOT NULL CHECK (member_count > 0),
    due_day SMALLINT NOT NULL CHECK (due_day BETWEEN 1 AND 31),
    monthly_payin NUMERIC(12,2) NOT NULL CHECK (monthly_payin > 0),
    status VARCHAR(20) NOT NULL
        CHECK (status IN ('planned', 'active', 'completed', 'cancelled'))
);

-- 3. CIRCLE MEMBERSHIPS
CREATE TABLE IF NOT EXISTS source.circle_memberships (
    membership_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES source.customers(customer_id),
    circle_id BIGINT NOT NULL REFERENCES source.money_circles(circle_id),
    payout_position SMALLINT NOT NULL CHECK (payout_position > 0),
    join_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL
        CHECK (status IN ('active', 'completed', 'cancelled')),
    UNIQUE (customer_id, circle_id),
    UNIQUE (circle_id, payout_position)
);

-- 4. INSTALLMENTS
CREATE TABLE IF NOT EXISTS source.installments (
    installment_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    membership_id BIGINT NOT NULL
        REFERENCES source.circle_memberships(membership_id),
    installment_number SMALLINT NOT NULL CHECK (installment_number > 0),
    original_due_date DATE NOT NULL,
    installment_amount NUMERIC(12,2) NOT NULL
        CHECK (installment_amount > 0),
    status VARCHAR(20) NOT NULL
        CHECK (status IN ('scheduled', 'paid', 'cancelled')),
    UNIQUE (membership_id, installment_number)
);

-- 5. PAYMENTS
-- One successful full payment per installment, or no payment.
CREATE TABLE IF NOT EXISTS source.payments (
    payment_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    installment_id BIGINT NOT NULL UNIQUE
        REFERENCES source.installments(installment_id),
    payment_date DATE NOT NULL,
    payment_amount NUMERIC(12,2) NOT NULL
        CHECK (payment_amount > 0)
);

-- 6. INSTALLMENT RESCHEDULES
CREATE TABLE IF NOT EXISTS source.installment_reschedules (
    reschedule_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    installment_id BIGINT NOT NULL
        REFERENCES source.installments(installment_id),
    previous_due_date DATE NOT NULL,
    revised_due_date DATE NOT NULL,
    recorded_at TIMESTAMP NOT NULL,
    reason VARCHAR(250)
);

-- 7. PREDICTION SNAPSHOTS
CREATE TABLE IF NOT EXISTS source.prediction_snapshots (
    snapshot_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    installment_id BIGINT NOT NULL UNIQUE
        REFERENCES source.installments(installment_id),
    prediction_timestamp TIMESTAMP NOT NULL,
    effective_due_date_at_prediction DATE NOT NULL,
    exclusion_reason VARCHAR(100),
    target_label SMALLINT CHECK (target_label IN (0, 1) OR target_label IS NULL),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =========================================
-- FULL PAYMENT VALIDATION
-- =========================================

CREATE OR REPLACE FUNCTION source.validate_full_payment()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    expected_amount NUMERIC(12,2);
BEGIN
    SELECT installment_amount
    INTO expected_amount
    FROM source.installments
    WHERE installment_id = NEW.installment_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Installment does not exist';
    END IF;

    IF NEW.payment_amount <> expected_amount THEN
        RAISE EXCEPTION
            'Payment must equal the full installment amount (%)',
            expected_amount;
    END IF;

    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_validate_full_payment
ON source.payments;

CREATE TRIGGER trg_validate_full_payment
BEFORE INSERT OR UPDATE ON source.payments
FOR EACH ROW
EXECUTE FUNCTION source.validate_full_payment();

-- =========================================
-- APPLICATION PERMISSIONS
-- =========================================

GRANT USAGE ON SCHEMA source TO finrisk_app;

GRANT SELECT, INSERT, UPDATE, DELETE
ON ALL TABLES IN SCHEMA source
TO finrisk_app;

GRANT USAGE, SELECT
ON ALL SEQUENCES IN SCHEMA source
TO finrisk_app;
