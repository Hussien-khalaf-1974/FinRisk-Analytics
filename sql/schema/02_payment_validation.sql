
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

CREATE TRIGGER trg_validate_full_payment
BEFORE INSERT OR UPDATE ON source.payments
FOR EACH ROW
EXECUTE FUNCTION source.validate_full_payment();
