# UPI Payment Reconciliation Tool

Automated reconciliation of Razorpay UPI settlement data 
against SAP General Ledger entries.

---

## The Problem

Finance teams at companies using both Razorpay and SAP spend 
3-4 hours daily manually matching payment records across two 
systems in Excel. This process is error-prone and creates 
compliance risk when mismatches go undetected.

## The Solution

A Python-based reconciliation tool that:
- Ingests Razorpay settlement CSV and SAP GL export
- Matches transactions using UTR number as the common key
- Classifies each transaction into one of four statuses
- Generates a color-coded Excel report and web dashboard

## Reconciliation Logic

| Status | Description |
|---|---|
| MATCHED | UTR found in SAP, amounts equal |
| AMOUNT MISMATCH | UTR found, but amounts differ |
| MISSING IN SAP | Payment in Razorpay, no SAP entry |
| GHOST ENTRY | SAP entry with no Razorpay payment |

## Tech Stack

- Python 3.12
- pandas — data processing and matching logic
- openpyxl — Excel report generation
- Streamlit — web dashboard
- python-dotenv — secure credential management

## Project Structure

upi-reconciliation/
├── data/                      # Input CSV files
├── output/                    # Generated reports
├── generate_mock_data.py      # Mock data generator
├── reconcile.py               # Core matching engine
├── report.py                  # Excel report generator
└── app.py                     # Streamlit dashboard

## How to Run

1. Clone the repository
2. Create virtual environment: python -m venv venv
3. Activate: venv\Scripts\activate
4. Install dependencies: pip install -r requirements.txt
5. Generate mock data: python generate_mock_data.py
6. Launch dashboard: streamlit run app.py
7. Upload both CSV files and click Run Reconciliation

## Key Technical Decisions

**O(1) lookup using dictionary:** SAP data is converted to a 
dictionary keyed by UTR before matching. This makes lookup 
instantaneous regardless of file size, versus O(n) linear 
scan through a list.

**Paise to rupee conversion:** Razorpay stores amounts in 
paise (1 INR = 100 paise). Conversion happens in the 
clean_data step before any comparison to prevent false 
mismatches.

**Data type consistency:** Both amount columns are cast to 
float before comparison to prevent type mismatch failures.

**Session state:** Streamlit reruns the script on every 
interaction. session_state preserves the reconciliation 
result across user actions without reprocessing.

## Business Impact

Reduces a 3-4 hour manual daily process to under 30 seconds.
Eliminates human error in transaction matching.
Provides structured exception report so finance teams focus 
on investigating mismatches, not finding them.