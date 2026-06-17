import os
from datetime import datetime

import kagglehub
import pandas as pd

from app.database import Base, engine, SessionLocal
from app.models import Ticket, AuditLog


DATASET_SLUG = "ahsanneural/synthetic-it-support-tickets"
IMPORT_LIMIT = 1000
CLEAR_EXISTING_DATA = False


def safe_text(value, default=""):
    if pd.isna(value):
        return default

    text = str(value).strip()

    if text.lower() in ["nan", "none", "null"]:
        return default

    return text


def normalize_priority(value):
    priority = safe_text(value, "medium").lower()

    if priority in ["low", "medium", "high"]:
        return priority

    return "medium"


def normalize_status(value):
    status = safe_text(value, "open").lower()

    if status in ["resolved"]:
        return "resolved"

    if status in ["in_progress", "in progress"]:
        return "in_progress"

    if status in ["closed", "closed_no_action", "closed no action"]:
        return "closed"

    return "open"


def build_title(row):
    issue_type = safe_text(row.get("issue_type"), "support issue")
    product_area = safe_text(row.get("product_area"), "platform")

    issue_type = issue_type.replace("_", " ").title()
    product_area = product_area.replace("_", " ").title()

    return f"{issue_type} in {product_area}"[:150]


def build_description(row):
    initial_message = safe_text(row.get("initial_message"), "No customer message available.")
    channel = safe_text(row.get("channel"), "unknown")
    customer_segment = safe_text(row.get("customer_segment"), "unknown")
    platform = safe_text(row.get("platform"), "unknown")
    region = safe_text(row.get("region"), "unknown")
    sla_plan = safe_text(row.get("sla_plan"), "standard")
    sentiment = safe_text(row.get("customer_sentiment"), "neutral")

    return (
        f"Customer message: {initial_message}\n\n"
        f"Channel: {channel}\n"
        f"Customer segment: {customer_segment}\n"
        f"Platform: {platform}\n"
        f"Region: {region}\n"
        f"SLA plan: {sla_plan}\n"
        f"Customer sentiment: {sentiment}"
    )


def detect_import_sla_risk(priority, sla_plan, sentiment, issue_type):
    priority = priority.lower()
    sla_plan = sla_plan.lower()
    sentiment = sentiment.lower()
    issue_type = issue_type.lower()

    if priority == "high":
        return True, "High priority imported ticket. Requires faster attention."

    if sla_plan in ["gold", "premium", "enterprise"]:
        return True, "Premium SLA plan detected. Needs faster resolution."

    if sentiment in ["negative", "very_negative"]:
        return True, "Negative customer sentiment detected."

    if issue_type in ["security_concern", "billing_problem", "account_access"]:
        return True, "Sensitive issue type detected."

    return False, "No immediate SLA risk detected during dataset import."


def find_csv_file(dataset_path):
    for root, dirs, files in os.walk(dataset_path):
        for file in files:
            if file.endswith(".csv"):
                return os.path.join(root, file)

    raise FileNotFoundError("No CSV file found in dataset folder.")


def import_dataset():
    print("Downloading/loading dataset from KaggleHub...")
    dataset_path = kagglehub.dataset_download(DATASET_SLUG)

    csv_path = find_csv_file(dataset_path)

    print(f"CSV found: {csv_path}")

    df = pd.read_csv(csv_path)

    print(f"Total rows in dataset: {len(df)}")

    df = df.head(IMPORT_LIMIT)

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        imported_count = 0

        for _, row in df.iterrows():
            priority = normalize_priority(row.get("priority"))
            status = normalize_status(row.get("status"))

            product_area = safe_text(row.get("product_area"), "general")
            issue_type = safe_text(row.get("issue_type"), "general")
            sla_plan = safe_text(row.get("sla_plan"), "standard")
            sentiment = safe_text(row.get("customer_sentiment"), "neutral")
            customer_id = safe_text(row.get("customer_id"), "unknown_customer")

            sla_risk, sla_message = detect_import_sla_risk(
                priority=priority,
                sla_plan=sla_plan,
                sentiment=sentiment,
                issue_type=issue_type
            )

            ticket = Ticket(
                title=build_title(row),
                description=build_description(row),
                customer_email=f"{customer_id.lower()}@example.com",
                status=status,
                priority=priority,
                category=product_area[:50],
                assigned_team=f"{product_area}_team"[:80],
                sla_risk=sla_risk,
                sla_message=sla_message,
                ai_summary=None,
            )

            db.add(ticket)
            imported_count += 1

            if imported_count % 100 == 0:
                db.commit()
                print(f"Imported {imported_count} tickets...")

        db.commit()

        log = AuditLog(
            ticket_id=None,
            action="dataset_imported",
            message=f"Imported {imported_count} tickets from Kaggle IT support dataset."
        )

        db.add(log)
        db.commit()

        print("\nDataset import completed successfully.")
        print(f"Imported tickets: {imported_count}")

    except Exception as error:
        db.rollback()
        print("Import failed.")
        print(error)

    finally:
        db.close()


if __name__ == "__main__":
    import_dataset()