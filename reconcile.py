import pandas as pd

def load_data():
    razorpay_df=pd.read_csv("data/razorpay_settlement.csv")
    sap_df=pd.read_csv("data/sap_gl_entries.csv")
    return razorpay_df,sap_df

def clean_data(razorpay_df,sap_df):
    #To convert paise to INR
    razorpay_df["amount_inr"]=razorpay_df["amount_paise"]/100
    # Strip whitespace from UTR columns (common real-world data issue)
    razorpay_df["utr"]=razorpay_df["utr"].astype(str).str.strip()
    sap_df["reference"]=sap_df["reference"].astype(str).str.strip()
    #Convert amounts to float
    razorpay_df["amount_inr"]=razorpay_df["amount_inr"].astype(float)
    sap_df["amount_inr"]=sap_df["amount_inr"].astype(float)
    return razorpay_df,sap_df

def build_sap_lookup(sap_df):
    sap_lookup={}

    for _,row in sap_df.iterrows():

        utr=row["reference"]
        sap_lookup[utr]={
            "document_number":row["document_number"],
            "amount_inr":row["amount_inr"],
            "posting_date":row["posting_date"],
            "description":row["description"]
    }

    return sap_lookup

def reconcile(razorpay_df,sap_lookup):
    results=[]
    
    for _,row in razorpay_df.iterrows():
        utr=row["utr"]
        razorpay_amount=row["amount_inr"]

        result={
            "payment_id":row["payment_id"],
            "utr":utr,
            "order_id":row["merchant_order_id"],
            "razorpay_amount":razorpay_amount,
            "sap_amount":None,
            "sap_document":None,
            "status":None,
            "remark":None  
        }

        if utr in sap_lookup:
            sap_amount=sap_lookup[utr]["amount_inr"]
            result["sap_amount"]= sap_amount
            result["sap_document"]=sap_lookup[utr]["document_number"]

            if razorpay_amount==sap_amount:
                result["status"]="MATCHED"
                result["remark"]="All Good"
            else:
                result["status"]="AMOUNT MISMATCH"
                difference=razorpay_amount-sap_amount
                result["remark"]=f"Difference of Rs.{difference:.2f}"
        else:
            result["status"]="MISSING IN SAP"
            result["remark"]="Payment Recieved,no SAP Entry found"
        results.append(result)
    return pd.DataFrame(results)

def find_ghost_entries(sap_df,reconciliation_df):
    matched_utrs=set(reconciliation_df["utr"].tolist())
    ghost_entries=[]
    for _,row in sap_df.iterrows():
        if row["reference"] not in matched_utrs:
            ghost_entries.append({
                "payment_id":None,
                "utr":row["reference"],
                "order_id":row["description"],
                "razorpay_amount":None,
                "sap_amount":row["amount_inr"],
                "sap_document":row["document_number"],
                "status":"GHOST ENTRY IN SAP",
                "remark":"SAP Entry has no corresponding Razorpay payment"
    
            })
    return pd.DataFrame(ghost_entries)

def main():
    print("Loading Data..")
    razorpay_df,sap_df=load_data()

    print("Cleaning Data..")
    razorpay_df,sap_df=clean_data(razorpay_df,sap_df)
    
    print("Building SAP lookup..")
    sap_lookup=build_sap_lookup(sap_df)

    print("Running Reconciliation..")
    reconciliation_df=reconcile(razorpay_df,sap_lookup)
    
    print("Finding ghost entries..")
    ghost_df=find_ghost_entries(sap_df,reconciliation_df)

    final_df=pd.concat([reconciliation_df,ghost_df],ignore_index=True)


    print("\n========== RECONCILIATION RESULTS ==========")
    print(f"Total transactions processed : {len(final_df)}")
    print(f"Matched                      : {len(final_df[final_df['status'] == 'MATCHED'])}")
    print(f"Amount Mismatches            : {len(final_df[final_df['status'] == 'AMOUNT MISMATCH'])}")
    print(f"Missing in SAP               : {len(final_df[final_df['status'] == 'MISSING IN SAP'])}")
    print(f"Ghost Entries in SAP         : {len(final_df[final_df['status'] == 'GHOST ENTRY IN SAP'])}")
    print("=============================================\n")

    print(final_df)


    return final_df

if __name__=="__main__":
    main()
