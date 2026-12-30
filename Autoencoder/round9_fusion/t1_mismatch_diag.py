# T1 diagnostic — why does the C8-vs-TD8(saved npz) cross-check report MISMATCH 2.49e-01
# while pooled stats reproduce R8 exactly? Compare arrays directly: keys, shapes, y identity,
# saved-TD8 pooled stats, per-battery diff pattern, rounding check.
import numpy as np

R8 = r"C:\Master Degree\Thesis\Autoencoder\round8_stage3"
R9 = r"C:\Master Degree\Thesis\Autoencoder\round9_fusion"

z = np.load(f"{R8}\\step4b_matched_880_preds.npz")
m = np.load(f"{R9}\\t1_clean7_vs_clean8_preds.npz")
print("npz keys:", sorted(z.files), "| t1 keys:", sorted(m.files))

y8, ym = z["y"], m["y"]
print("y identical:", np.array_equal(y8, ym), "| shapes:", y8.shape, ym.shape)

mine = m["C8"]
td8 = z["TD8"]
print("saved TD8 pooled R2:", round(float(1 - np.sum((td8 - y8) ** 2) / np.sum((y8 - y8.mean()) ** 2)), 4),
      "| pooled MAE:", round(float(np.abs(td8 - y8).mean()), 4))

d = np.abs(td8 - mine)
bounds = np.cumsum([276, 276, 276, 52])  # battery row counts in BATTS order
for name, b in zip(["B0005", "B0006", "B0007", "B0018"], bounds):
    lo = b - [276, 276, 276, 52][["B0005", "B0006", "B0007", "B0018"].index(name)]
    print(f"{name}: max|diff|={d[lo:b].max():.4f} mean={d[lo:b].mean():.4f}")
print("overall: max|diff|=%.4f | n(diff>1e-6)=%d | n(diff>0.05)=%d" % (d.max(), (d > 1e-6).sum(), (d > 0.05).sum()))

# rounding check: is saved TD8 quantized (e.g., 2 decimals)?
r = np.round(td8, 2)
print("saved TD8 == round(TD8,2):", np.array_equal(td8, r), "| == round(TD8,4):", np.array_equal(td8, np.round(td8, 4)))
