# Resolve the tolerance paradox: exact-match count vs merge_asof behaviour
import pandas as pd
BASE = r"C:\Master Degree\Thesis\NASA DataSet\1. BatteryAgingARC-FY08Q4"
OUT = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
cap = pd.read_csv(f"{BASE}\\NASA_Capacity_Data.csv")
cap["Battery_ID"] = cap["Battery_ID"].astype(int); cap["Cycle"] = cap["Cycle"].astype("int64")
print("capacity rows:", len(cap), "| dup (Battery,Cycle):", cap.duplicated(['Battery_ID','Cycle']).sum())
df_raw = pd.read_csv(f"{OUT}\\precheck_spectra_raw.csv")
eis = df_raw[["Battery", "Cycle"]].copy()
eis["Battery_ID"] = eis["Battery"].map({"B0005":1,"B0006":2,"B0007":3,"B0018":4})
eis["Cycle"] = eis["Cycle"].astype("int64")
exact = pd.merge(eis, cap, on=["Battery_ID","Cycle"], how="inner")
print("exact (Battery,Cycle) matches:", len(exact), "per battery:", exact.Battery.value_counts().to_dict())
# where do the non-matching EIS cycles sit?
mm = eis.merge(cap[['Battery_ID','Cycle']], on=['Battery_ID','Cycle'], how='left', indicator=True)
miss = mm[mm._merge=='left_merge'] if '_merge' in mm else mm[mm._merge=='left_only']
print("non-matching EIS cycles:", miss[['Battery','Cycle']].to_string(index=False))
# are capacity cycles contiguous 1..N per battery?
for b in [1,2,3,4]:
    cc = cap[cap.Battery_ID==b].Cycle
    print(f"battery {b}: cap cycles {cc.min()}..{cc.max()} count={len(cc)} contiguous={list(cc)==list(range(cc.min(),cc.max()+1))}")
