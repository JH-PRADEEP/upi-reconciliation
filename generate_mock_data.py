import pandas as pd
import random
import uuid
from datetime import datetime,timedelta
random.seed(42)

def generate_utr():
    bank_codes = ["HDFC", "ICIC", "SBIN", "AXIS", "KKBK"]
    bank = random.choice(bank_codes)
    numbers = str(random.randint(10000000000000000, 99999999999999999))
    return f"{bank}{numbers}"


def generate_payment_id():
    return "pay_" + uuid.uuid4().hex[:14].upper()

settlement_date = datetime(2024, 1, 15)

razorpay_payments = []

for i in range(20):
    payment = {
        "payment_id": generate_payment_id(),
        "utr": generate_utr(),
        "amount_paise": random.choice([50000, 120000, 85000, 200000, 35000, 99000]),
        "currency": "INR",
        "status": "captured",
        "settled_at": settlement_date + timedelta(hours=random.randint(0, 23)),
        "merchant_order_id": f"ORD_{str(i+1).zfill(3)}"
    }
    razorpay_payments.append(payment)

razorpay_df = pd.DataFrame(razorpay_payments)
razorpay_df.to_csv("data/razorpay_settlement.csv", index=False)
print(f"Razorpay file created: {len(razorpay_df)} payments")
print(razorpay_df.head())

sap_entries = []

for i, row in razorpay_df.iterrows():

    # Scenario: 2 payments missing in SAP (index 15 and 16)
    if i in [15, 16]:
        continue

    amount_inr = row["amount_paise"] / 100

    # Scenario: 2 amount mismatches (index 10 and 11)
    if i in [10, 11]:
        amount_inr = amount_inr - 50

    entry = {
        "document_number": f"14000000{str(i+1).zfill(2)}",
        "posting_date": settlement_date.strftime("%Y-%m-%d"),
        "gl_account": "100001",
        "amount_inr": amount_inr,
        "currency": "INR",
        "reference": row["utr"],
        "description": f"UPI Payment - {row['merchant_order_id']}"
    }
    sap_entries.append(entry)

# Scenario: 1 ghost entry (exists in SAP, no payment in Razorpay)
ghost_entry = {
    "document_number": "1400000099",
    "posting_date": settlement_date.strftime("%Y-%m-%d"),
    "gl_account": "100001",
    "amount_inr": 1500.00,
    "currency": "INR",
    "reference": generate_utr(),
    "description": "UPI Payment - ORD_GHOST"
}
sap_entries.append(ghost_entry)

sap_df = pd.DataFrame(sap_entries)
sap_df.to_csv("data/sap_gl_entries.csv", index=False)
print(f"SAP file created: {len(sap_df)} entries")
print(sap_df.head())