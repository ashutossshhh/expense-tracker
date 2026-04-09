# ============================================================
# dashboard.py — Generates a self-contained HTML dashboard.
# Opens in any browser. No internet needed to view it.
# ============================================================

import os
import sys
import json
import pandas as pd
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


def generate(income_df, expense_df, monthly_df, category_df,
             anomalies_df, food_summary_df, payment_df, top_df):
    """
    Takes all analysis dataframes and writes a dashboard HTML file.
    """

    # ── Helper: convert dataframe to JSON for charts ─────────
    def to_json(df):
        return json.dumps(df.to_dict(orient="records"), default=str)

    # ── Compute top-level summary numbers ────────────────────
    total_income  = income_df["amount"].sum()
    total_expense = expense_df["amount"].sum()
    net_savings   = total_income - total_expense
    savings_rate  = round((net_savings / total_income) * 100, 1) if total_income else 0
    total_txns    = len(expense_df)
    avg_daily     = round(expense_df.groupby("date")["amount"].sum().mean())

    # ── Build HTML ────────────────────────────────────────────
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Expense Dashboard</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
          background: #f5f5f7; color: #1d1d1f; font-size: 14px; }}
  .header {{ background: #1d1d1f; color: white; padding: 24px 32px; }}
  .header h1 {{ font-size: 22px; font-weight: 500; }}
  .header p  {{ font-size: 13px; color: #888; margin-top: 4px; }}
  .container {{ max-width: 1100px; margin: 0 auto; padding: 24px 32px; }}
  .grid4 {{ display: grid; grid-template-columns: repeat(4,1fr); gap: 12px; margin-bottom: 24px; }}
  .grid2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 24px; }}
  .grid3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 16px; margin-bottom: 24px; }}
  .card {{ background: white; border-radius: 12px; padding: 20px; }}
  .metric-val {{ font-size: 24px; font-weight: 500; margin: 4px 0; }}
  .metric-lbl {{ font-size: 12px; color: #888; }}
  .metric-sub {{ font-size: 12px; color: #888; margin-top: 2px; }}
  .card-title {{ font-size: 13px; font-weight: 500; color: #888;
                 text-transform: uppercase; letter-spacing: .05em; margin-bottom: 16px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  th {{ text-align: left; color: #888; font-weight: 500;
        padding: 6px 8px; border-bottom: 1px solid #f0f0f0; }}
  td {{ padding: 8px 8px; border-bottom: 1px solid #f5f5f5; }}
  tr:last-child td {{ border-bottom: none; }}
  .bar-wrap {{ background: #f5f5f5; border-radius: 4px; height: 6px; width: 100%; }}
  .bar-fill {{ height: 6px; border-radius: 4px; background: #534AB7; }}
  .amt {{ text-align: right; font-weight: 500; }}
  .tag {{ display: inline-block; padding: 2px 8px; border-radius: 6px;
          font-size: 11px; font-weight: 500; }}
  .tag-p {{ background: #f0eeff; color: #534AB7; }}
  .tag-g {{ background: #e6f4ea; color: #1e7e34; }}
  .tag-a {{ background: #fff3e0; color: #e65100; }}
  canvas {{ max-height: 240px; }}
</style>
</head>
<body>

<div class="header">
  <h1>Expense Dashboard</h1>
  <p>
    {expense_df['date'].min().strftime('%d %b %Y')} →
    {expense_df['date'].max().strftime('%d %b %Y')} &nbsp;·&nbsp;
    {total_txns} transactions
  </p>
</div>

<div class="container">

  <!-- Summary metrics -->
  <div class="grid4">
    <div class="card">
      <div class="metric-lbl">Total income</div>
      <div class="metric-val">₹{total_income:,.0f}</div>
    </div>
    <div class="card">
      <div class="metric-lbl">Total expenses</div>
      <div class="metric-val">₹{total_expense:,.0f}</div>
    </div>
    <div class="card">
      <div class="metric-lbl">Net savings</div>
      <div class="metric-val" style="color:{'#1e7e34' if net_savings>0 else '#c0392b'}">
        ₹{net_savings:,.0f}
      </div>
    </div>
    <div class="card">
      <div class="metric-lbl">Avg daily spend</div>
      <div class="metric-val">₹{avg_daily:,}</div>
      <div class="metric-sub">Savings rate: {savings_rate}%</div>
    </div>
  </div>

  <!-- Monthly chart + Category breakdown -->
  <div class="grid2">
    <div class="card">
      <div class="card-title">Monthly spending vs income</div>
      <canvas id="monthlyChart"></canvas>
    </div>
    <div class="card">
      <div class="card-title">Spending by category</div>
      <canvas id="categoryChart"></canvas>
    </div>
  </div>

  <!-- Food breakdown + Payment methods -->
  <div class="grid2">
    <div class="card">
      <div class="card-title">Food breakdown</div>
      <canvas id="foodChart"></canvas>
    </div>
    <div class="card">
      <div class="card-title">Payment method</div>
      <canvas id="paymentChart"></canvas>
    </div>
  </div>

  <!-- Category table + Top transactions -->
  <div class="grid2">
    <div class="card">
      <div class="card-title">Category summary</div>
      <table>
        <tr><th>Category</th><th>Transactions</th><th style="text-align:right">Total</th></tr>
        {"".join([
            f"<tr><td>{r['category']}</td>"
            f"<td><div class='bar-wrap'><div class='bar-fill' style='width:{min(100, round(r['total_spent']/category_df['total_spent'].max()*100))}%'></div></div></td>"
            f"<td class='amt'>₹{r['total_spent']:,.0f}</td></tr>"
            for _, r in category_df.iterrows()
        ])}
      </table>
    </div>

    <div class="card">
      <div class="card-title">Top 10 transactions</div>
      <table>
        <tr><th>Date</th><th>Description</th><th style="text-align:right">Amount</th></tr>
        {"".join([
            f"<tr><td>{pd.Timestamp(r['date']).strftime('%d %b')}</td>"
            f"<td>{r['description'][:28]}</td>"
            f"<td class='amt'>₹{r['amount']:,.0f}</td></tr>"
            for _, r in top_df.iterrows()
        ])}
      </table>
    </div>
  </div>

  <!-- Anomalies -->
  <div class="card" style="margin-bottom:24px">
    <div class="card-title">Anomaly detection — unusual spends (IQR method)</div>
    <table>
      <tr><th>Date</th><th>Category</th><th>Description</th><th style="text-align:right">Amount</th></tr>
      {"".join([
          f"<tr><td>{pd.Timestamp(r['date']).strftime('%d %b %Y')}</td>"
          f"<td><span class='tag tag-p'>{r['category']}</span></td>"
          f"<td>{r['description']}</td>"
          f"<td class='amt'>₹{r['amount']:,.0f}</td></tr>"
          for _, r in anomalies_df.head(15).iterrows()
      ])}
    </table>
  </div>

  <!-- Monthly summary table -->
  <div class="card" style="margin-bottom:24px">
    <div class="card-title">Monthly summary</div>
    <table>
      <tr><th>Month</th><th style="text-align:right">Income</th>
          <th style="text-align:right">Expenses</th>
          <th style="text-align:right">Savings</th>
          <th style="text-align:right">Savings rate</th></tr>
      {"".join([
          f"<tr><td>{r['month']}</td>"
          f"<td class='amt'>₹{r['total_income']:,.0f}</td>"
          f"<td class='amt'>₹{r['total_spent']:,.0f}</td>"
          f"<td class='amt' style='color:{'#1e7e34' if r['savings']>0 else '#c0392b'}'>"
          f"₹{r['savings']:,.0f}</td>"
          f"<td class='amt'>{r['savings_rate']}%</td></tr>"
          for _, r in monthly_df.iterrows()
      ])}
    </table>
  </div>

</div>

<script>
const PURPLE = '#534AB7', TEAL = '#1D9E75', CORAL = '#D85A30',
      AMBER  = '#BA7517', PINK = '#D4537E', BLUE  = '#378ADD';

// Monthly chart
const mData = {to_json(monthly_df[['month','total_spent','total_income']])};
new Chart(document.getElementById('monthlyChart'), {{
  type: 'bar',
  data: {{
    labels: mData.map(d => d.month),
    datasets: [
      {{ label: 'Expenses', data: mData.map(d => d.total_spent),
         backgroundColor: CORAL, borderRadius: 4 }},
      {{ label: 'Income',   data: mData.map(d => d.total_income),
         backgroundColor: TEAL,  borderRadius: 4 }}
    ]
  }},
  options: {{ plugins: {{ legend: {{ position: 'bottom' }} }},
              scales: {{ y: {{ ticks: {{ callback: v => '₹' + (v/1000).toFixed(0) + 'k' }} }} }} }}
}});

// Category chart (top 8)
const cData = {to_json(category_df.head(8)[['category','total_spent']])};
new Chart(document.getElementById('categoryChart'), {{
  type: 'doughnut',
  data: {{
    labels: cData.map(d => d.category),
    datasets: [{{ data: cData.map(d => d.total_spent),
      backgroundColor: [PURPLE,CORAL,TEAL,AMBER,PINK,BLUE,'#639922','#888780'],
      borderWidth: 0 }}]
  }},
  options: {{ plugins: {{ legend: {{ position: 'bottom', labels: {{ boxWidth: 10, font: {{ size: 11 }} }} }} }} }}
}});

// Food chart
const fData = {to_json(food_summary_df)};
new Chart(document.getElementById('foodChart'), {{
  type: 'bar',
  data: {{
    labels: fData.map(d => d.food_type),
    datasets: [{{ label: 'Amount', data: fData.map(d => d.amount),
      backgroundColor: [PURPLE,TEAL,CORAL,AMBER,PINK,BLUE], borderRadius: 4 }}]
  }},
  options: {{ plugins: {{ legend: {{ display: false }} }},
              scales: {{ y: {{ ticks: {{ callback: v => '₹' + (v/1000).toFixed(1) + 'k' }} }} }} }}
}});

// Payment chart
const pData = {to_json(payment_df)};
new Chart(document.getElementById('paymentChart'), {{
  type: 'doughnut',
  data: {{
    labels: pData.map(d => d.payment_method),
    datasets: [{{ data: pData.map(d => d.total_spent),
      backgroundColor: [PURPLE, TEAL], borderWidth: 0 }}]
  }},
  options: {{ plugins: {{ legend: {{ position: 'bottom' }} }} }}
}});
</script>
</body>
</html>"""

    # ── Write the HTML file ───────────────────────────────────
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    output_path = os.path.join(config.OUTPUT_DIR, "dashboard.html")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"  Dashboard saved → {output_path}")
    return output_path


if __name__ == "__main__":
    from loader import load_all_csvs
    from cleaner import clean
    from analyzer import (monthly_summary, category_summary,
                          detect_anomalies, food_analysis,
                          payment_method_summary, top_transactions)

    print("Loading...")
    raw_df = load_all_csvs()
    income_df, expense_df = clean(raw_df)

    print("Analysing...")
    monthly_df  = monthly_summary(expense_df, income_df)
    category_df = category_summary(expense_df)
    anomalies_df = detect_anomalies(expense_df)
    food_df, food_summary_df = food_analysis(expense_df)
    payment_df  = payment_method_summary(expense_df)
    top_df      = top_transactions(expense_df)

    print("Generating dashboard...")
    path = generate(income_df, expense_df, monthly_df, category_df,
                    anomalies_df, food_summary_df, payment_df, top_df)

    print(f"\nDone! Open this file in your browser:")
    print(f"  open {path}")
