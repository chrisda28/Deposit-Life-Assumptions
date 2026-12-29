import pandas as pd

zions = pd.read_csv("call_reports/zions_dec25callreport.SDF", sep=";", dtype=str)

ASSET_CODE = "RCON2170"
LIAB_CODE = "RCON2948"
EQUITY_CODE = "RCONG105"
BUCKETS = ["0-3 months", "3-12 months", "1-3 years",
                "3-5 years", "5-15 years", "15+ years"] # fixed-rate: time left to maturity; floating-rate: time until next rate reset

MORTGAGE_CODES = ["RCONA564", "RCONA565", "RCONA566",
                  "RCONA567", "RCONA568", "RCONA569"]

OTHER_LOAN_CODES = ["RCONA570", "RCONA571", "RCONA572",
                    "RCONA573", "RCONA574", "RCONA575"]

MBS_CODES = ["RCONA555", "RCONA556", "RCONA557",
             "RCONA558", "RCONA559", "RCONA560"]

OTHER_SECURITY_CODES = ["RCONA549", "RCONA550", "RCONA551",
                        "RCONA552", "RCONA553", "RCONA554"]

def get_amount(df, code):
    row = df[df["MDRM #"] == code]
    val = float(row["Value"].iloc[0])
    return val

assets = get_amount(zions, ASSET_CODE)
liabilities = get_amount(zions, LIAB_CODE)
equity = get_amount(zions, EQUITY_CODE)

# print(assets - liabilities - equity)   # comes out to zero

loans = pd.DataFrame({
    "bucket": BUCKETS,
    "mortgages": [get_amount(zions, code) for code in MORTGAGE_CODES],
    "other_loans": [get_amount(zions, code) for code in OTHER_LOAN_CODES],
})
print(loans)

bucketed_loans = loans["mortgages"].sum() + loans["other_loans"].sum()
total_loans = get_amount(zions, "RCON5369") + get_amount(zions, "RCONB528")
print(bucketed_loans / total_loans) # buckets cover 99.5% of loans

securities = pd.DataFrame({
    "bucket": BUCKETS,
    "mbs": [get_amount(zions, code) for code in MBS_CODES],
    "other_securities": [get_amount(zions, code) for code in OTHER_SECURITY_CODES],
})
print(securities)

# These mortgage-backed securities are only reported in two buckets
other_mbs_short = get_amount(zions, "RCONA561")  # 3 years or less
other_mbs_long = get_amount(zions, "RCONA562")   # over 3 years

bucketed_securities = (securities["mbs"].sum() + securities["other_securities"].sum()
                       + other_mbs_short + other_mbs_long)
total_securities = get_amount(zions, "RCONJJ34") + get_amount(zions, "RCON1773")
print(bucketed_securities / total_securities)