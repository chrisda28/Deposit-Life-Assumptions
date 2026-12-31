import pandas as pd
import numpy as np

zions = pd.read_csv("call_reports/zions_dec25callreport.SDF", sep=";", dtype=str)
yields = pd.read_csv("yieldcurve06-25.csv", index_col="observation_date")

MATURITIES = { # doing yield labels by year
    "DGS1MO": 1/12, "DGS3MO": 0.25, "DGS6MO": 0.5, "DGS1": 1, "DGS2": 2, "DGS3": 3,
    "DGS5": 5, "DGS7": 7, "DGS10": 10, "DGS20": 20, "DGS30": 30,
}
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

CD_BUCKETS = ["0-3 months", "3-12 months", "1-3 years", "3+ years"]

SMALL_CD_CODES = ["RCONHK07", "RCONHK08", "RCONHK09", "RCONHK10"]  # $250K or less
LARGE_CD_CODES = ["RCONHK12", "RCONHK13", "RCONHK14", "RCONHK15"]  # over $250K

BORROWING_BUCKETS = ["0-1 year", "1-3 years", "3-5 years", "5+ years"]

FHLB_CODES = ["RCONF055", "RCONF056", "RCONF057", "RCONF058"]
OTHER_BORROWING_CODES = ["RCONF060", "RCONF061", "RCONF062", "RCONF063"]

def get_amount(df, code):
    row = df[df["MDRM #"] == code]
    val = float(row["Value"].iloc[0])
    return val

assets = get_amount(zions, ASSET_CODE)
liabilities = get_amount(zions, LIAB_CODE)
equity = get_amount(zions, EQUITY_CODE)

print(assets - liabilities - equity)   # comes out to zero

loans = pd.DataFrame({
    "bucket": BUCKETS,
    "mortgages": [get_amount(zions, code) for code in MORTGAGE_CODES],
    "other_loans": [get_amount(zions, code) for code in OTHER_LOAN_CODES],
})
print(loans)

bucketed_loans = loans["mortgages"].sum() + loans["other_loans"].sum()
total_loans = get_amount(zions, "RCON5369") + get_amount(zions, "RCONB528") #loans held for sale + loans held for investment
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
print(bucketed_securities / total_securities) # 1
print(other_mbs_short, other_mbs_long)

cds = pd.DataFrame({
    "bucket": CD_BUCKETS,
    "small_cds": [get_amount(zions, code) for code in SMALL_CD_CODES],
    "large_cds": [get_amount(zions, code) for code in LARGE_CD_CODES],
})
print(cds)

bucketed_cds = cds["small_cds"].sum() + cds["large_cds"].sum()

total_cds = (get_amount(zions, "RCON6648")    # under $100K
             + get_amount(zions, "RCONJ473")  # $100K to $250K
             + get_amount(zions, "RCONJ474")) # over $250K

print(bucketed_cds / total_cds) # .9999

borrowings = pd.DataFrame({
    "bucket": BORROWING_BUCKETS,
    "fhlb": [get_amount(zions, code) for code in FHLB_CODES],
    "other_borrowings": [get_amount(zions, code) for code in OTHER_BORROWING_CODES],
})
print(borrowings)

bucketed_borrowings = borrowings["fhlb"].sum() + borrowings["other_borrowings"].sum()
total_borrowings = get_amount(zions, "RCON3190")

print(bucketed_borrowings / total_borrowings)  # 1


# Deposits with no maturity date: the call report gives amounts but no timing ----
noninterest_deposits = get_amount(zions, "RCON6631")
interest_checking = get_amount(zions, "RCON2215") - noninterest_deposits  # estimate
money_market = get_amount(zions, "RCON6810")
savings = get_amount(zions, "RCON0352")

no_maturity_deposits = noninterest_deposits + interest_checking + money_market + savings
print(noninterest_deposits, interest_checking, money_market, savings)
print(no_maturity_deposits / liabilities)


# Cash and very short-term lending: treating as 0-3 months
short_term_assets = (get_amount(zions, "RCON0081")    # cash that earns no interest
                     + get_amount(zions, "RCON0071")  # balances at other banks, including the Fed
                     + get_amount(zions, "RCONB987")  # federal funds sold (lent out)
                     + get_amount(zions, "RCONB989")) # securities bought under resale agreements

# Very short-term borrowing: treated as 0-3 months
short_term_funding = (get_amount(zions, "RCONB993")    # federal funds purchased (borrowed)
                      + get_amount(zions, "RCONB995")) # securities sold under repurchase agreements

print(short_term_assets, short_term_funding)

# starting to get zero coupon rates
par_curve = yields.loc["2025-12-31"].rename(MATURITIES).sort_index() / 100  # percent to decimal
print(par_curve)

# Par yields at every half year, filling gaps with straight lines
times = np.arange(0.5, 30.5, 0.5)
par_yields = np.interp(times, par_curve.index, par_curve.values)

# Bootstrapping. solve for one discount factor at a time, shortest first
discount_factors = []
for par_yield in par_yields:
    coupon = par_yield / 2
    discount_factor = (1 - coupon * sum(discount_factors)) / (1 + coupon)
    discount_factors.append(discount_factor)

# Turn discount factors into yearly zero-coupon rates
discount_factors = np.array(discount_factors)
zero_rates = 2 * (discount_factors ** (-1 / (2 * times)) - 1)
zero_curve = pd.Series(zero_rates, index=times)
zero_curve = pd.concat([par_curve.loc[:0.25], zero_curve])  # bills pay no coupons, so their yields are already zero rates
print(zero_curve.loc[[0.5, 1, 2, 5, 10, 20, 30]])