import pandas as pd

zions = pd.read_csv("call_reports/zions_dec25callreport.SDF", sep=";", dtype=str)
print(zions.head())
print(zions.shape)
print(zions[zions["MDRM #"] == "RCON2170"])