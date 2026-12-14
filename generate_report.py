"""Automated sales report: python generate_report.py [input.csv]"""
import sys, io, base64
from datetime import datetime
import pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

path = sys.argv[1] if len(sys.argv) > 1 else "sales_raw.csv"
df = pd.read_csv(path, parse_dates=["order_date"])

# ---- 1. Clean (and keep a log of what was fixed) ----
log = []
n = len(df)
df = df.drop_duplicates(); log.append(f"Removed {n - len(df)} duplicate rows")
df["region"] = df["region"].fillna("").str.strip().str.title()
blank = (df["region"] == "").sum()
df.loc[df["region"] == "", "region"] = "Unknown"; log.append(f"Filled {blank} blank regions with 'Unknown'")
log.append("Cleaned region spelling (spaces and capital letters)")
log.append(f"Rows used in report: {len(df)}")

# ---- 2. Summarise ----
total, orders = df["amount"].sum(), len(df)
by_region = df.groupby("region")["amount"].sum().sort_values(ascending=False)
pivot = df.pivot_table(index="region", columns="category", values="amount", aggfunc="sum", fill_value=0)
monthly = df.set_index("order_date")["amount"].resample("ME").sum()
top5 = df.groupby("product")["amount"].sum().sort_values(ascending=False).head(5)

# ---- 3. Charts (embedded in the HTML as images) ----
def png(fig):
    b = io.BytesIO(); fig.savefig(b, format="png", dpi=110, bbox_inches="tight"); plt.close(fig)
    return base64.b64encode(b.getvalue()).decode()

fig, ax = plt.subplots(figsize=(6, 3.5)); (monthly / 1e5).plot.bar(ax=ax, color="#059669")
ax.set_xticklabels(monthly.index.strftime("%b"), rotation=0); ax.set_title("Monthly sales (Rs lakh)"); ax.set_xlabel("")
ax.spines[["top", "right"]].set_visible(False); c1 = png(fig)
fig, ax = plt.subplots(figsize=(6, 3.5)); (by_region / 1e5).plot.barh(ax=ax, color="#064e3b"); ax.invert_yaxis()
ax.set_title("Sales by region (Rs lakh)"); ax.set_ylabel(""); ax.spines[["top", "right"]].set_visible(False); c2 = png(fig)

# ---- 4. Write the report ----
stamp = datetime.now().strftime("%d %b %Y, %H:%M")
best = by_region.index[0]
html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Sales report</title>
<style>body{{font-family:Arial,sans-serif;max-width:900px;margin:30px auto;color:#1f2937}}h1{{color:#064e3b}}
.kpi{{display:flex;gap:16px}}.card{{flex:1;background:#ecfdf5;border-radius:10px;padding:14px}}.card b{{font-size:24px;color:#064e3b}}
table{{border-collapse:collapse;margin:10px 0}}td,th{{border:1px solid #d1d5db;padding:6px 12px;text-align:right}}th{{background:#064e3b;color:#fff}}
.imgs{{display:flex;gap:10px}}.imgs img{{width:49%}}small{{color:#6b7280}}</style></head><body>
<h1>Sales report</h1><small>Generated {stamp} from {path}</small>
<p><b>Bottom line:</b> Total sales are Rs {total:,.0f} from {orders} orders. {best} is the top region with Rs {by_region.iloc[0]:,.0f} ({by_region.iloc[0]/total*100:.1f}%).</p>
<div class="kpi"><div class="card">Total sales<br><b>Rs {total:,.0f}</b></div><div class="card">Orders<br><b>{orders}</b></div>
<div class="card">Average order<br><b>Rs {total/orders:,.0f}</b></div></div>
<div class="imgs"><img src="data:image/png;base64,{c1}"><img src="data:image/png;base64,{c2}"></div>
<h3>Sales by region and category (Rs)</h3>{pivot.map(lambda x: f"{x:,.0f}").to_html()}
<h3>Top 5 products (Rs)</h3>{top5.map(lambda x: f"{x:,.0f}").to_frame("Sales").to_html()}
<h3>Data cleaning log</h3><ul>{''.join(f'<li>{l}</li>' for l in log)}</ul></body></html>"""
open("output/sales_report.html", "w", encoding="utf-8").write(html)
pivot.to_csv("output/summary_region_category.csv")
print("\n".join(log)); print(f"Total Rs {total:,.0f} | Orders {orders} | Top region {best}")
print("Report saved: output/sales_report.html")
