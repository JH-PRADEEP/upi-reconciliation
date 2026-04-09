import streamlit as st
import pandas as pd
from reconcile import clean_data,build_sap_lookup,reconcile,find_ghost_entries
from report import generate_report_bytes

st.set_page_config(
    page_title="UPI Reconciliation Tool",
    page_icon="💳",
    layout="wide"
)

st.title("UPI Payment Reconciliation Tool")
st.markdown(
    "Automated matching of Razorpay settlement data against SAP GL Entries."
    "Upload both files to generate your reconciliation report."
)
st.divider()

col1,col2=st.columns(2)

with col1:
    st.subheader("📁 Razorpay Settlement File")
    razorpay_file=st.file_uploader(
        "Upload CSV",
        type=["csv"],
        key="razorpay"
    )

with col2:
    st.subheader("📁 SAP GL Entries File")
    sap_file=st.file_uploader(
        "Upload CSV",
        type=["csv"],
        key="sap"
    )

st.divider()

if razorpay_file and sap_file:
    if st.button("▶ Run Reconciliation", type="primary", use_container_width=True):

        with st.spinner("Running reconciliation..."):

            razorpay_df = pd.read_csv(razorpay_file)
            sap_df = pd.read_csv(sap_file)

            razorpay_df, sap_df = clean_data(razorpay_df, sap_df)
            sap_lookup = build_sap_lookup(sap_df)
            reconciliation_df = reconcile(razorpay_df, sap_lookup)
            ghost_df = find_ghost_entries(sap_df, reconciliation_df)
            ghost_df = ghost_df.dropna(axis=1, how="all")
            final_df = pd.concat(
                [reconciliation_df, ghost_df],
                ignore_index=True
            )

        st.success("Reconciliation complete!")
        st.session_state["final_df"] = final_df

else:
    st.info("Please upload both files to enable reconciliation.")

if "final_df" in st.session_state:
    final_df = st.session_state["final_df"]

    total = len(final_df)
    matched = len(final_df[final_df["status"] == "MATCHED"])
    mismatches = len(final_df[final_df["status"] == "AMOUNT MISMATCH"])
    missing_sap = len(final_df[final_df["status"] == "MISSING IN SAP"])
    ghost = len(final_df[final_df["status"] == "GHOST ENTRY IN SAP"])
    match_rate = (matched / total * 100) if total > 0 else 0

    st.divider()
    st.subheader("📊 Summary")

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Total Transactions", total)
    m2.metric("✅ Matched", matched)
    m3.metric("⚠️ Amount Mismatches", mismatches)
    m4.metric("❌ Missing in SAP", missing_sap)
    m5.metric("👻 Ghost Entries", ghost)

    st.markdown(f"**Match Rate: {match_rate:.1f}%**")

    st.divider()
    st.subheader("📋 Detailed Results")

    def color_rows(row):
        if row["status"] == "MATCHED":
            return ["background-color: #C6EFCE"] * len(row)
        elif row["status"] == "AMOUNT MISMATCH":
            return ["background-color: #FFEB9C"] * len(row)
        elif row["status"] in ["MISSING IN SAP", "GHOST ENTRY IN SAP"]:
            return ["background-color: #FFC7CE"] * len(row)
        return [""] * len(row)

    styled_df = final_df.style.apply(color_rows, axis=1)
    st.dataframe(styled_df, use_container_width=True, height=500)

    st.divider()

    report_bytes = generate_report_bytes(final_df)
    st.download_button(
        label="📥 Download Excel Report",
        data=report_bytes,
        file_name="reconciliation_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )