import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from reconcile import load_data, clean_data, build_sap_lookup, reconcile, find_ghost_entries

COLORS = {
    "matched": "C6EFCE",
    "mismatch": "FFEB9C",
    "missing_sap": "FFC7CE",
    "ghost": "FFC7CE",
    "header_bg": "1F4E79",
    "header_font": "FFFFFF",
    "summary_label": "D9E1F2",
    "summary_header": "1F4E79"
}

def make_fill(hex_color):
    return PatternFill(
        start_color=hex_color,
        end_color=hex_color,
        fill_type="solid"
    )


def make_border():
    thin = Side(style="thin", color="CCCCCC")
    return Border(top=thin, bottom=thin, left=thin, right=thin)


def style_header_row(ws, row_num, num_cols):
    for col in range(1, num_cols + 1):
        cell = ws.cell(row=row_num, column=col)
        cell.fill = make_fill(COLORS["header_bg"])
        cell.font = Font(
            bold=True,
            color=COLORS["header_font"],
            size=11
        )
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = make_border()

def write_reconciliation_sheet(wb, final_df):
    ws = wb.active
    ws.title = "Reconciliation Report"

    headers = [
        "Payment ID", "UTR Number", "Order ID",
        "Razorpay Amount (₹)", "SAP Amount (₹)",
        "SAP Document", "Status", "Remark"
    ]

    ws.append(headers)
    style_header_row(ws, 1, len(headers))
    ws.row_dimensions[1].height = 25

    status_colors = {
        "MATCHED": COLORS["matched"],
        "AMOUNT MISMATCH": COLORS["mismatch"],
        "MISSING IN SAP": COLORS["missing_sap"],
        "GHOST ENTRY IN SAP": COLORS["ghost"]
    }

    for row_idx, (_, data_row) in enumerate(final_df.iterrows(), start=2):
        row_data = [
            data_row["payment_id"],
            data_row["utr"],
            data_row["order_id"],
            data_row["razorpay_amount"],
            data_row["sap_amount"],
            data_row["sap_document"],
            data_row["status"],
            data_row["remark"]
        ]

        ws.append(row_data)

        status = data_row["status"]
        fill_color = status_colors.get(status, "FFFFFF")
        row_fill = make_fill(fill_color)

        for col in range(1, len(headers) + 1):
            cell = ws.cell(row=row_idx, column=col)
            cell.fill = row_fill
            cell.border = make_border()
            cell.alignment = Alignment(vertical="center")

            if col in [4, 5]:
                cell.number_format = '₹#,##0.00'

    col_widths = [22, 28, 12, 22, 18, 18, 22, 38]
    for i, width in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = width

    ws.freeze_panes = "A2"

def write_summary_sheet(wb, final_df):
    ws = wb.create_sheet(title="Summary")

    total = len(final_df)
    matched = len(final_df[final_df["status"] == "MATCHED"])
    mismatches = len(final_df[final_df["status"] == "AMOUNT MISMATCH"])
    missing_sap = len(final_df[final_df["status"] == "MISSING IN SAP"])
    ghost = len(final_df[final_df["status"] == "GHOST ENTRY IN SAP"])
    match_rate = (matched / total * 100) if total > 0 else 0

    total_razorpay = final_df["razorpay_amount"].sum()
    total_sap = final_df["sap_amount"].sum()

    ws.column_dimensions["A"].width = 35
    ws.column_dimensions["B"].width = 20

    title_cell = ws["A1"]
    title_cell.value = "Reconciliation Summary"
    title_cell.font = Font(bold=True, size=14, color=COLORS["header_bg"])
    ws.merge_cells("A1:B1")
    ws.row_dimensions[1].height = 30

    ws["A2"].value = "Report Date"
    ws["B2"].value = "15-Jan-2024"

    ws["A3"].value = ""

    summary_data = [
        ("Total Transactions", total),
        ("Matched", matched),
        ("Amount Mismatches", mismatches),
        ("Missing in SAP", missing_sap),
        ("Ghost Entries in SAP", ghost),
        ("", ""),
        ("Match Rate", f"{match_rate:.1f}%"),
        ("Total Razorpay Amount", total_razorpay),
        ("Total SAP Amount", total_sap),
    ]

    for row_idx, (label, value) in enumerate(summary_data, start=4):
        label_cell = ws.cell(row=row_idx, column=1)
        value_cell = ws.cell(row=row_idx, column=2)

        label_cell.value = label
        value_cell.value = value

        label_cell.fill = make_fill(COLORS["summary_label"])
        label_cell.font = Font(bold=True, size=11)
        label_cell.border = make_border()
        label_cell.alignment = Alignment(vertical="center")

        value_cell.border = make_border()
        value_cell.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )
        value_cell.font = Font(size=11)

        ws.row_dimensions[row_idx].height = 22

def generate_report():
    print("Loading and reconciling data...")
    razorpay_df, sap_df = load_data()
    razorpay_df, sap_df = clean_data(razorpay_df, sap_df)
    sap_lookup = build_sap_lookup(sap_df)
    reconciliation_df = reconcile(razorpay_df, sap_lookup)
    ghost_df = find_ghost_entries(sap_df, reconciliation_df)
    ghost_df = ghost_df.dropna(axis=1, how="all")
    final_df = pd.concat([reconciliation_df, ghost_df], ignore_index=True)

    print("Creating Excel workbook...")
    wb = Workbook()

    write_reconciliation_sheet(wb, final_df)
    write_summary_sheet(wb, final_df)

    output_path = "output/reconciliation_report.xlsx"
    wb.save(output_path)

    print(f"Report saved: {output_path}")
    print(f"Total rows: {len(final_df)}")

def generate_report_bytes(final_df):
    from io import BytesIO
    wb = Workbook()
    write_reconciliation_sheet(wb, final_df)
    write_summary_sheet(wb, final_df)
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()


if __name__ == "__main__":
    generate_report()