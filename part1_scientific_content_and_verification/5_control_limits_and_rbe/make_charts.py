"""Static mock-ups of the monitoring views (Power BI pages would show the same measures)."""
import os
import pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
HERE = os.path.dirname(os.path.abspath(__file__)); P1 = os.path.dirname(HERE)
PV = os.path.join(P1, "4_production_verification", "output"); OUT = os.path.join(HERE, "output")
IMG = os.path.join(os.path.dirname(P1), "docs", "images"); os.makedirs(IMG, exist_ok=True)
rec = pd.read_csv(f"{PV}/reconciliation_report.csv")
rbe = pd.read_csv(f"{OUT}/rbe_decisions.csv"); ctl = pd.read_csv(f"{OUT}/assay_control_limits.csv", dtype={"run_date": str})
capa = pd.read_csv(f"{PV}/after_capa/reconciliation_report.csv")
tx1 = pd.read_csv(os.path.join(P1, "3_interface_test_cases", "test_execution_report_run1.csv"))
tx2 = pd.read_csv(os.path.join(P1, "3_interface_test_cases", "test_execution_report_run2_after_fix.csv"))
BAD = {"MISSING_IN_LIMS", "UNMATCHED_SOURCE_ID", "DUPLICATE_IN_LIMS", "STALE_VERSION", "VALUE_MISMATCH", "ORPHAN_IN_LIMS"}

# ---- 1. Data-flow health dashboard ----
fig = plt.figure(figsize=(15, 8.2))
fig.suptitle("Production verification: instrument → LIMS data-flow health (synthetic data)", fontsize=15, weight="bold", y=1.02)
gs = fig.add_gridspec(2, 4, height_ratios=[1, 3.3])
n = len(rec); ok = (~rec.requires_investigation).sum()
kpis = [("Records reconciled", n), ("Match rate", f"{ok/n*100:.1f}%"), ("Open exceptions", n - ok),
        ("RBE eligible", f"{(rbe.rbe_decision=='RBE_ELIGIBLE').mean()*100:.0f}%")]
for k, (lab, v) in enumerate(kpis):
    a = fig.add_subplot(gs[0, k]); a.axis("off")
    a.add_patch(FancyBboxPatch((0.05, 0.05), 0.9, 0.9, boxstyle="round,pad=0.02", fc="#F3F6FA", ec="#999", transform=a.transAxes))
    a.text(0.5, 0.6, str(v), ha="center", fontsize=22, weight="bold", color="#C0392B" if k == 2 else "#1F4E79")
    a.text(0.5, 0.22, lab, ha="center", fontsize=11)
a = fig.add_subplot(gs[1, :2]); vc = rec.status.value_counts().sort_values()
a.barh(vc.index, vc.values, color=["#C0392B" if s in BAD else "#2E86C1" for s in vc.index])
for y, v in enumerate(vc.values): a.text(v + 0.8, y, str(v), va="center")
a.set_title("Reconciliation status (blue = pass, red = investigate)"); a.set_xlabel("Sample/test records")
a = fig.add_subplot(gs[1, 2:])
before = rec.status[rec.status.isin(BAD)].value_counts(); after = capa.status[capa.status.isin(BAD)].value_counts()
cats = sorted(BAD & (set(before.index) | set(after.index)))
x = range(len(cats)); w = 0.38
a.bar([i - w/2 for i in x], [before.get(c, 0) for c in cats], w, label="Before CAPA", color="#C0392B")
a.bar([i + w/2 for i in x], [after.get(c, 0) for c in cats], w, label="After CAPA (IT/OT fix)", color="#27AE60")
a.set_xticks(list(x)); a.set_xticklabels([c.replace("_", "\n") for c in cats], fontsize=9)
a.set_title("CAPA effectiveness check: exceptions by type"); a.set_ylabel("Records"); a.legend()
plt.tight_layout(); plt.savefig(f"{IMG}/data_flow_health_dashboard.png", dpi=140, bbox_inches="tight"); plt.close()

# ---- 2. Assay-control charts ----
fig, axes = plt.subplots(1, 2, figsize=(15, 4.8))
for a, (c, g) in zip(axes, ctl.groupby("control")):
    g = g.sort_values("run_date"); xs = pd.to_datetime(g.run_date).dt.strftime("%m-%d")
    a.plot(xs, g.value, marker="o", color="#1F4E79")
    a.axhline(g["mean"].iloc[0], color="green", lw=1, label="Mean")
    a.axhline(g.lcl.iloc[0], color="red", ls="--", lw=1, label="±3 SD control limits"); a.axhline(g.ucl.iloc[0], color="red", ls="--", lw=1)
    bad = g[~g.in_control]
    a.scatter(pd.to_datetime(bad.run_date).dt.strftime("%m-%d"), bad.value, s=220, facecolors="none", edgecolors="red", lw=2)
    for _, b in bad.iterrows():
        a.annotate("Out of control →\nrun results to manual review", (pd.to_datetime(b.run_date).strftime("%m-%d"), b.value),
                   xytext=(10, 0), textcoords="offset points", color="red", fontsize=9, va="center")
    a.axvspan(-0.5, 5.5, color="grey", alpha=0.08); a.text(0, a.get_ylim()[1], " baseline (locked)", va="top", fontsize=8)
    a.set_title(c + " – I-chart"); a.set_xlabel("Run date (2025)"); a.legend(fontsize=8, loc="lower left")
plt.tight_layout(); plt.savefig(f"{IMG}/assay_control_charts.png", dpi=140, bbox_inches="tight"); plt.close()

# ---- 3. Test execution summary ----
fig, ax = plt.subplots(figsize=(12, 4.8))
ids = tx1.test_id.tolist(); y = range(len(ids))
for i, (a, b) in enumerate(zip(tx1.result, tx2.result)):
    ax.scatter(0, i, s=420, marker="s", color="#27AE60" if a == "PASS" else "#C0392B")
    ax.scatter(1, i, s=420, marker="s", color="#27AE60" if b == "PASS" else "#C0392B")
    if a != "PASS": ax.text(1.18, i, tx1.findings.iloc[i] + "  → fixed by IT/OT, re-tested", va="center", fontsize=9, color="#C0392B")
ax.set_yticks(list(y)); ax.set_yticklabels([f"{t}  {r}" for t, r in zip(ids, tx1.requirement)], fontsize=8.5); ax.invert_yaxis()
ax.set_xticks([0, 1]); ax.set_xticklabels([f"Run 1\n{(tx1.result=='PASS').sum()}/12 pass", f"Run 2 (after fix)\n{(tx2.result=='PASS').sum()}/12 pass"])
ax.set_xlim(-0.5, 3.2); ax.grid(False); [sp.set_visible(False) for sp in ax.spines.values()]
ax.set_title("Interface verification – expected (my spec + reference calculator) vs. actual LIMS in test environment", fontsize=11, weight="bold", loc="right")
plt.savefig(f"{IMG}/test_execution_summary.png", dpi=140, bbox_inches="tight"); plt.close()

# ---- 4. Architecture / ownership ----
fig, ax = plt.subplots(figsize=(15, 6.6)); ax.axis("off"); ax.set_xlim(0, 15); ax.set_ylim(0, 6.6)
def box(x, y, w, h, t, c, fs=9.5, ec="#333", ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", fc=c, ec=ec, lw=1.6, ls=ls)); ax.text(x+w/2, y+h/2, t, ha="center", va="center", fontsize=fs)
def arr(a, b, c="black", ls="-"): ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", lw=1.5, color=c, ls=ls))
ME, IT = "#DFF0D8", "#ECECEC"
ax.text(0.2, 6.35, "PART 1 (80%) – Scientific content & verification of instrument-to-LIMS data", fontsize=11, weight="bold", color="#1F4E79")
ax.add_patch(FancyBboxPatch((9.6, 6.28), 0.3, 0.2, boxstyle="square,pad=0", fc=ME, ec="#2E7D32")); ax.text(10.0, 6.38, "owned by me (QC Scientist, Data)", fontsize=9, va="center")
ax.add_patch(FancyBboxPatch((13.0, 6.28), 0.3, 0.2, boxstyle="square,pad=0", fc=IT, ec="#777")); ax.text(13.4, 6.38, "owned by IT/OT", fontsize=9, va="center")
box(0.3, 4.9, 2.2, 0.9, "Instruments\nEmpower · SoftMax Pro\n· QX Manager", "#E8EEF7")
box(3.3, 4.9, 2.6, 0.9, "Lab bus platform\n(configured, administered)", IT, ec="#777")
box(6.7, 4.9, 2.0, 0.9, "LIMS", "#DDF0FA")
box(3.0, 3.1, 3.2, 1.3, "1 · Mapping specs & rules\nreportable · units · rounding\nLOQ · versions · SST", ME, ec="#2E7D32")
box(6.6, 3.1, 2.6, 1.3, "2 · Reference calculator\nexpected values\nfrom the spec", ME, ec="#2E7D32")
box(9.6, 3.1, 2.4, 1.3, "3 · Interface test cases\nexpected vs actual\n(run 1: 10/12 → run 2: 12/12)", ME, ec="#2E7D32", fs=9)
box(9.6, 4.9, 2.4, 0.9, "4 · Daily reconciliation\nof production output", ME, ec="#2E7D32")
box(12.5, 4.9, 2.3, 0.9, "5 · Control limits\n& RBE", ME, ec="#2E7D32")
box(12.5, 3.1, 2.3, 1.3, "Triage → defect / IT ticket\n/ deviation / CAPA\n→ regression", "#F7E1E1", fs=9)
arr((2.5, 5.35), (3.3, 5.35)); arr((5.9, 5.35), (6.7, 5.35)); arr((8.7, 5.35), (9.6, 5.35)); arr((12.0, 5.35), (12.5, 5.35))
arr((4.6, 4.4), (4.6, 4.9), "#2E7D32", "--"); ax.text(4.7, 4.6, "spec configured by IT/OT", fontsize=8, color="#2E7D32")
arr((6.2, 3.75), (6.6, 3.75)); arr((9.2, 3.75), (9.6, 3.75)); arr((12.0, 3.75), (12.5, 3.75)); arr((13.65, 4.9), (13.65, 4.4))
ax.add_patch(FancyBboxPatch((0.05, 0.1), 14.9, 2.4, boxstyle="round,pad=0.02", fc="none", ec="#7D3C98", lw=2, ls="--"))
ax.text(0.2, 2.25, "PART 2 (20%) – Enterprise ELT: LIMS, Benchling, Veeva → Fivetran → Snowflake → dbt → Power BI", fontsize=10.5, weight="bold", color="#7D3C98")
box(0.3, 0.35, 2.3, 1.3, "LIMS · Benchling ELN\n· Veeva Vault QMS", "#E8EEF7"); box(3.4, 0.45, 2.0, 1.1, "Fivetran\n(extract + load)", IT, ec="#777")
box(6.2, 0.45, 2.2, 1.1, "Snowflake\nRAW → STAGING → MARTS", IT, ec="#777"); box(9.2, 0.45, 2.2, 1.1, "dbt models + tests\n(business logic)", ME, ec="#2E7D32"); box(12.2, 0.45, 2.4, 1.1, "Power BI\nQC dashboards", ME, ec="#2E7D32")
arr((2.6, 1.0), (3.4, 1.0)); arr((5.4, 1.0), (6.2, 1.0)); arr((8.4, 1.0), (9.2, 1.0)); arr((11.4, 1.0), (12.2, 1.0))
plt.savefig(f"{IMG}/architecture.png", dpi=150, bbox_inches="tight"); plt.close()
print("charts written to docs/images")
