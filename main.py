import pandas as pd

zions = pd.read_csv("call_reports/zions_dec25callreport.SDF", sep=";", dtype=str)

ASSET_CODE = "RCON2170"
LIAB_CODE = "RCON2948"
EQUITY_CODE = "RCONG105"
BUCKETS = ["0-3 months", "3-12 months", "1-3 years",
"3-5 years", "5-15 years", "15+ years"] # time left to maturity, not entire len of loan
MORTGAGE_CODES = ["RCONA564", "RCONA565", "RCONA566",
                  "RCONA567", "RCONA568", "RCONA569"]

OTHER_LOAN_CODES = ["RCONA570", "RCONA571", "RCONA572",
                    "RCONA573", "RCONA574", "RCONA575"]

def get_amount(df, code):
    row = df[df["MDRM #"] == code]
    val = float(row["Value"].iloc[0])
    return val

assets = get_amount(zions, ASSET_CODE)
liabilities = get_amount(zions, LIAB_CODE)
equity = get_amount(zions, EQUITY_CODE)

# print(assets - liabilities - equity)   # comes out to zero

