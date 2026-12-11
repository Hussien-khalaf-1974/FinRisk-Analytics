
from calendar import monthrange
from datetime import date, datetime, timedelta
from decimal import Decimal
from getpass import getpass
from random import Random

import psycopg


# =========================================
# CONFIGURATION
# =========================================

RANDOM_SEED = 42
NUMBER_OF_CUSTOMERS = 300
NUMBER_OF_CIRCLES = 30

# Synthetic customer risk profiles (project assumptions, not real company data).
CUSTOMER_RISK_PROFILE_DISTRIBUTION = {
    "low": 0.40,
    "medium": 0.40,
    "high": 0.20,
}

CUSTOMER_SIGNIFICANT_DELAY_PROBABILITY = {
    "low": 0.05,
    "medium": 0.20,
    "high": 0.40,
}

rng = Random(RANDOM_SEED)


# =========================================
# HELPER FUNCTIONS
# =========================================

def random_date(start_date, end_date):
    days = (end_date - start_date).days
    return start_date + timedelta(days=rng.randint(0, days))


def installment_due_date(start_date, due_day, installment_number):
    month_index = start_date.month - 1 + installment_number - 1
    year = start_date.year + month_index // 12
    month = month_index % 12 + 1

    last_day = monthrange(year, month)[1]
    actual_day = min(due_day, last_day)

    return date(year, month, actual_day)


# =========================================
# DATABASE CONNECTION
# =========================================

password = getpass("Enter finrisk_app password: ")

connection = psycopg.connect(
    host="localhost",
    port=5432,
    dbname="finrisk_analytics_v2",
    user="finrisk_app",
    password=password,
)

try:
    with connection:
        with connection.cursor() as cursor:

            current_user = cursor.execute(
                "SELECT current_user"
            ).fetchone()[0]

            if current_user != "finrisk_app":
                raise RuntimeError(
                    f"Unexpected database user: {current_user}"
                )

            # Prevent accidental duplicate generation.
            tables = [
                "customers",
                "money_circles",
                "circle_memberships",
                "installments",
                "payments",
                "installment_reschedules",
                "prediction_snapshots",
            ]

            existing_data = {}

            for table in tables:
                count = cursor.execute(
                    f"SELECT COUNT(*) FROM source.{table}"
                ).fetchone()[0]

                existing_data[table] = count

            if any(existing_data.values()):
                raise RuntimeError(
                    "Source tables are not empty. "
                    "Generation stopped to prevent duplicate data. "
                    f"Existing rows: {existing_data}"
                )

            print("Database connection verified.")
            print("Starting synthetic data generation...")

            # =========================================
            # 1. CUSTOMERS
            # =========================================

            customer_ids = []

            for i in range(1, NUMBER_OF_CUSTOMERS + 1):
                registration_date = random_date(
                    date(2022, 1, 1),
                    date(2023, 12, 31),
                )

                customer_id = cursor.execute(
                    """
                    INSERT INTO source.customers
                        (customer_code, registration_date)
                    VALUES (%s, %s)
                    RETURNING customer_id
                    """,
                    (f"CUST-{i:04d}", registration_date),
                ).fetchone()[0]

                customer_ids.append(customer_id)

            print(f"Customers created: {len(customer_ids)}")

            # Assign one persistent risk profile to each customer.
            risk_profile_names = list(CUSTOMER_RISK_PROFILE_DISTRIBUTION.keys())
            risk_profile_weights = list(CUSTOMER_RISK_PROFILE_DISTRIBUTION.values())

            assigned_profiles = rng.choices(
                risk_profile_names,
                weights=risk_profile_weights,
                k=len(customer_ids),
            )

            customer_risk_profiles = dict(
                zip(customer_ids, assigned_profiles)
            )

            risk_profile_counts = {
                profile: assigned_profiles.count(profile)
                for profile in risk_profile_names
            }

            print("Customer risk profiles assigned:")
            for profile, count in risk_profile_counts.items():
                print(f"  {profile.title()}: {count}")

            # =========================================
            # 2. MONEY CIRCLES
            # =========================================

            circle_ids = []

            for i in range(1, NUMBER_OF_CIRCLES + 1):
                start_date = date(
                    rng.randint(2024, 2024),
                    rng.randint(1, 12),
                    1,
                )

                duration = rng.choice([6, 10, 12])
                member_count = rng.randint(8, 12)
                due_day = rng.choice([5, 10, 15, 20, 25, 28, 30, 31])
                monthly_payin = Decimal(
                    str(rng.randrange(500, 5001, 100))
                )

                circle_id = cursor.execute(
                    """
                    INSERT INTO source.money_circles (
                        circle_code,
                        start_date,
                        duration_months,
                        member_count,
                        due_day,
                        monthly_payin,
                        status
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    RETURNING circle_id
                    """,
                    (
                        f"CIRCLE-{i:03d}",
                        start_date,
                        duration,
                        member_count,
                        due_day,
                        monthly_payin,
                        "completed",
                    ),
                ).fetchone()[0]

                circle_ids.append(
                    (
                        circle_id,
                        start_date,
                        duration,
                        member_count,
                        due_day,
                        monthly_payin,
                    )
                )

            print(f"Money circles created: {len(circle_ids)}")

            # =========================================
            # 3. MEMBERSHIPS
            # 4. INSTALLMENTS
            # 5. PAYMENTS
            # 6. RESCHEDULES
            # 7. PREDICTION SNAPSHOTS
            # =========================================

            total_memberships = 0
            total_installments = 0
            total_payments = 0
            total_reschedules = 0
            total_snapshots = 0

            target_counts = {0: 0, 1: 0, "excluded": 0}

            for (
                circle_id,
                start_date,
                duration,
                member_count,
                due_day,
                monthly_payin,
            ) in circle_ids:

                selected_customers = rng.sample(
                    customer_ids,
                    member_count,
                )

                for position, customer_id in enumerate(
                    selected_customers,
                    start=1,
                ):

                    membership_id = cursor.execute(
                        """
                        INSERT INTO source.circle_memberships (
                            customer_id,
                            circle_id,
                            payout_position,
                            join_date,
                            status
                        )
                        VALUES (%s, %s, %s, %s, %s)
                        RETURNING membership_id
                        """,
                        (
                            customer_id,
                            circle_id,
                            position,
                            start_date - timedelta(days=rng.randint(5, 30)),
                            "completed",
                        ),
                    ).fetchone()[0]

                    total_memberships += 1

                    for installment_number in range(1, duration + 1):

                        original_due_date = installment_due_date(
                            start_date,
                            due_day,
                            installment_number,
                        )

                        prediction_timestamp = datetime.combine(
                            original_due_date - timedelta(days=3),
                            datetime.min.time(),
                        ).replace(hour=9)

                        effective_due_date = original_due_date
                        exclusion_reason = None
                        reschedule_type = None

                        # Small number of rescheduling cases.
                        reschedule_probability = rng.random()

                        if reschedule_probability < 0.04:
                            reschedule_type = "before_prediction"

                            effective_due_date = (
                                original_due_date
                                + timedelta(days=rng.randint(7, 14))
                            )

                            prediction_timestamp = datetime.combine(
                                effective_due_date - timedelta(days=3),
                                datetime.min.time(),
                            ).replace(hour=9)

                            recorded_at = datetime.combine(
                                effective_due_date - timedelta(days=5),
                                datetime.min.time(),
                            ).replace(hour=10)

                        elif reschedule_probability < 0.06:
                            reschedule_type = "after_prediction"
                            exclusion_reason = (
                                "POST_PREDICTION_RESCHEDULED"
                            )

                            revised_due_date = (
                                original_due_date
                                + timedelta(days=rng.randint(7, 14))
                            )

                            recorded_at = datetime.combine(
                                original_due_date - timedelta(days=2),
                                datetime.min.time(),
                            ).replace(hour=10)

                        installment_id = cursor.execute(
                            """
                            INSERT INTO source.installments (
                                membership_id,
                                installment_number,
                                original_due_date,
                                installment_amount,
                                status
                            )
                            VALUES (%s, %s, %s, %s, %s)
                            RETURNING installment_id
                            """,
                            (
                                membership_id,
                                installment_number,
                                original_due_date,
                                monthly_payin,
                                "scheduled",
                            ),
                        ).fetchone()[0]

                        total_installments += 1

                        if reschedule_type == "before_prediction":
                            cursor.execute(
                                """
                                INSERT INTO source.installment_reschedules (
                                    installment_id,
                                    previous_due_date,
                                    revised_due_date,
                                    recorded_at,
                                    reason
                                )
                                VALUES (%s, %s, %s, %s, %s)
                                """,
                                (
                                    installment_id,
                                    original_due_date,
                                    effective_due_date,
                                    recorded_at,
                                    "Synthetic pre-prediction reschedule",
                                ),
                            )

                            total_reschedules += 1

                        elif reschedule_type == "after_prediction":
                            cursor.execute(
                                """
                                INSERT INTO source.installment_reschedules (
                                    installment_id,
                                    previous_due_date,
                                    revised_due_date,
                                    recorded_at,
                                    reason
                                )
                                VALUES (%s, %s, %s, %s, %s)
                                """,
                                (
                                    installment_id,
                                    original_due_date,
                                    revised_due_date,
                                    recorded_at,
                                    "Synthetic post-prediction reschedule",
                                ),
                            )

                            total_reschedules += 1

                        # Payment outcome depends on the customer's persistent risk profile.
                        # Target 1 = significant delay (7+ days) or unpaid.
                        # Target 0 = on time or up to 6 days late.
                        # Conditional outcome proportions preserve the Dataset v1 pattern.

                        risk_profile = customer_risk_profiles[customer_id]
                        significant_delay_probability = (
                            CUSTOMER_SIGNIFICANT_DELAY_PROBABILITY[risk_profile]
                        )

                        payment_offset = None

                        if rng.random() < significant_delay_probability:
                            # Within Target 1: 11/18 paid 7+ days late, 7/18 unpaid.
                            if rng.random() < (11 / 18):
                                payment_offset = rng.randint(7, 25)
                        else:
                            # Within Target 0: 65/82 on time, 17/82 up to 6 days late.
                            if rng.random() < (65 / 82):
                                payment_offset = rng.randint(-2, 0)
                            else:
                                payment_offset = rng.randint(1, 6)

                        if payment_offset is not None:
                            payment_date = (
                                effective_due_date
                                + timedelta(days=payment_offset)
                            )

                            cursor.execute(
                                """
                                INSERT INTO source.payments (
                                    installment_id,
                                    payment_date,
                                    payment_amount
                                )
                                VALUES (%s, %s, %s)
                                """,
                                (
                                    installment_id,
                                    payment_date,
                                    monthly_payin,
                                ),
                            )

                            total_payments += 1

                            cursor.execute(
                                """
                                UPDATE source.installments
                                SET status = 'paid'
                                WHERE installment_id = %s
                                """,
                                (installment_id,),
                            )

                        # Target label
                        if exclusion_reason is not None:
                            target_label = None
                            target_counts["excluded"] += 1

                        elif payment_offset is None:
                            target_label = 1
                            target_counts[1] += 1

                        elif payment_offset <= 6:
                            target_label = 0
                            target_counts[0] += 1

                        else:
                            target_label = 1
                            target_counts[1] += 1

                        cursor.execute(
                            """
                            INSERT INTO source.prediction_snapshots (
                                installment_id,
                                prediction_timestamp,
                                effective_due_date_at_prediction,
                                exclusion_reason,
                                target_label
                            )
                            VALUES (%s, %s, %s, %s, %s)
                            """,
                            (
                                installment_id,
                                prediction_timestamp,
                                (
                                    original_due_date
                                    if reschedule_type == "after_prediction"
                                    else effective_due_date
                                ),
                                exclusion_reason,
                                target_label,
                            ),
                        )

                        total_snapshots += 1

            print("\nSynthetic data generation completed.")

            print(f"Customers: {len(customer_ids)}")
            print(f"Money circles: {len(circle_ids)}")
            print(f"Memberships: {total_memberships}")
            print(f"Installments: {total_installments}")
            print(f"Payments: {total_payments}")
            print(f"Reschedules: {total_reschedules}")
            print(f"Prediction snapshots: {total_snapshots}")

            print("\nTarget distribution:")
            print(f"Target 0: {target_counts[0]}")
            print(f"Target 1: {target_counts[1]}")
            print(f"Excluded: {target_counts['excluded']}")

finally:
    connection.close()
