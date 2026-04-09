# Business Requirements Document
## UPI Payment Reconciliation Automation

**Version:** 1.0  
**Date:** January 2024  
**Author:** JH PRADEEP  
**Status:** Completed

---

## 1. Executive Summary

Sri Venkatesh Traders processes 150-200 UPI payments daily 
through Razorpay. The finance team manually reconciles these 
payments against SAP GL entries every morning, consuming 
3-4 hours of staff time and introducing human error risk.

This document defines requirements for an automated 
reconciliation tool to eliminate this manual process.

---

## 2. Problem Statement

### Current State (As-Is Process)

1. Finance executive downloads Razorpay settlement CSV daily
2. Extracts SAP GL entries for the same date
3. Manually matches transactions in Excel using UTR numbers
4. Highlights matched/unmatched rows by hand
5. Emails exception summary to manager
6. Investigates mismatches individually

**Pain Points:**
- 3-4 hours consumed daily on a repeatable task
- Human error rate increases with transaction volume
- No audit trail of reconciliation activity
- Delayed detection of missing SAP postings
- Undetected ghost entries create compliance risk

### Future State (To-Be Process)

1. Finance executive uploads both files to the tool
2. Clicks Run Reconciliation
3. Reviews exception report (mismatches only)
4. Downloads formatted Excel report for records

**Time reduced from 3-4 hours to under 5 minutes.**

---

## 3. Scope

### In Scope
- UPI payments processed via Razorpay
- SAP FI General Ledger entries (GL account 100001)
- Daily settlement reconciliation
- Four exception categories as defined below

### Out of Scope
- Card payments, netbanking, wallets
- SAP AP/AR modules
- Real-time reconciliation
- Direct SAP system integration

---

## 4. Functional Requirements

### FR-001: File Ingestion
The system shall accept Razorpay settlement CSV and SAP GL 
CSV as inputs via file upload.

### FR-002: Data Validation
The system shall convert Razorpay amounts from paise to INR 
before comparison. The system shall strip whitespace from 
UTR fields before matching.

### FR-003: Transaction Matching
The system shall match transactions using UTR number as the 
primary key. Each transaction shall be classified into 
exactly one of four statuses: MATCHED, AMOUNT MISMATCH, 
MISSING IN SAP, GHOST ENTRY IN SAP.

### FR-004: Exception Reporting
The system shall generate a color-coded Excel report with 
matched transactions in green, amount mismatches in amber, 
and exceptions in red.

### FR-005: Summary Dashboard
The system shall display total transaction count, match 
count, mismatch count, missing count, ghost entry count, 
and overall match rate percentage.

### FR-006: Report Download
The system shall provide the reconciliation report as a 
downloadable Excel file with two sheets: detailed results 
and summary.

---

## 5. Data Flow
Razorpay Settlement CSV          SAP GL Export CSV
|                                |
└──────────┬─────────────────────┘
▼
Data Cleaning Layer
(paise→INR, strip whitespace,
type casting)
▼
SAP Dictionary Lookup
(UTR → SAP entry mapping)
▼
Matching Engine
(UTR comparison + amount
comparison per transaction)
▼
┌────────────┴──────────────┐
▼                           ▼
Excel Report              Streamlit Dashboard
(openpyxl)                (color-coded table
+ metric cards)

---

## 6. Field Mapping

| Razorpay Field | SAP Field | Matching Rule |
|---|---|---|
| utr | reference | Must be exactly equal |
| amount_paise / 100 | amount_inr | Must be equal after conversion |
| settled_at | posting_date | Used for display only |
| payment_id | document_number | Used for traceability |

---

## 7. Exception Handling Rules

| Exception Type | Trigger Condition | Business Action |
|---|---|---|
| MATCHED | UTR found, amounts equal | No action needed |
| AMOUNT MISMATCH | UTR found, amounts differ | Investigate — likely fee deduction error or manual entry typo |
| MISSING IN SAP | UTR in Razorpay, not in SAP | Finance to post missing GL entry |
| GHOST ENTRY | UTR in SAP, not in Razorpay | Escalate — possible duplicate posting or fraud |

---

## 8. UAT Test Cases

| Test ID | Scenario | Input | Expected Output |
|---|---|---|---|
| TC-001 | Perfect match | Same UTR, same amount in both files | Status: MATCHED |
| TC-002 | Amount mismatch | Same UTR, different amounts | Status: AMOUNT MISMATCH, difference shown |
| TC-003 | Missing in SAP | UTR in Razorpay, absent in SAP | Status: MISSING IN SAP |
| TC-004 | Ghost entry | UTR in SAP, absent in Razorpay | Status: GHOST ENTRY IN SAP |
| TC-005 | Paise conversion | Razorpay: 120000, SAP: 1200.0 | Status: MATCHED (correct conversion) |
| TC-006 | Whitespace in UTR | UTR with trailing space | Status: MATCHED (strip handles it) |
| TC-007 | Empty file upload | One file missing | Run button not shown |
| TC-008 | Large file | 1000+ row file | Completes without crash |

---

## 9. Assumptions

- SAP GL export contains Reference field populated with UTR
- Razorpay settlement file follows standard column format
- One settlement file covers one calendar day
- All amounts in Razorpay file are in paise

---

## 10. Glossary

| Term | Definition |
|---|---|
| UTR | Unique Transaction Reference — 22-character ID generated by NPCI for every UPI transaction |
| Paise | Smallest Indian currency unit. 1 INR = 100 paise |
| GL | General Ledger — master record of all financial transactions in SAP |
| Settlement | Daily batch payout from Razorpay to merchant bank account |
| Reconciliation | Process of verifying two sets of records agree |
| Ghost Entry | SAP posting with no corresponding real payment |