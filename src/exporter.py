"""
Exporter — handles CSV, JSON, and HTML report export from the Test Data Manager.
"""

import csv
import json
import os
from datetime import datetime


def export_csv(records: list[dict], filepath: str) -> None:
    """Export records to a CSV file."""
    if not records:
        raise ValueError("No records to export.")
    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)


def export_json(records: list[dict], filepath: str) -> None:
    """Export records to a JSON file."""
    if not records:
        raise ValueError("No records to export.")
    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump({"exported_at": datetime.now().isoformat(),
                   "count": len(records), "records": records}, f, indent=2)


def export_report(records: list[dict], validation: dict,
                  stats: dict, filepath: str) -> None:
    """Generate and save an HTML quality report for a dataset."""
    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    pass_rate = round((validation["valid"] / validation["total"]) * 100, 1) \
        if validation["total"] > 0 else 0
    status_color = "#27AE60" if pass_rate == 100 else "#E67E22" if pass_rate >= 80 else "#E74C3C"

    # Stats table rows
    stats_rows = ""
    for col, s in stats.items():
        stats_rows += f"""<tr>
          <td><strong>{col}</strong></td>
          <td>{s.get('count', '-')}</td>
          <td>{s.get('null_count', '-')}</td>
          <td>{s.get('unique_values', '-')}</td>
          <td>{s.get('min', '-')}</td>
          <td>{s.get('max', '-')}</td>
          <td>{s.get('mean', '-')}</td>
        </tr>"""

    # Preview rows (first 20)
    preview_headers = "".join(f"<th>{k}</th>" for k in records[0].keys()) if records else ""
    preview_rows = ""
    for row in records[:20]:
        preview_rows += "<tr>" + "".join(f"<td>{v}</td>" for v in row.values()) + "</tr>"

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Data Quality Report</title>
  <style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #F4F6F9; margin: 0; }}
    .header {{ background: #1B4F8A; color: white; padding: 24px 32px; }}
    .header h1 {{ font-size: 20px; margin: 0; }}
    .header p {{ font-size: 12px; opacity: 0.7; margin-top: 4px; }}
    .section {{ background: white; margin: 16px 24px; border-radius: 8px;
                padding: 20px 24px; box-shadow: 0 2px 6px rgba(0,0,0,0.07); }}
    .section h2 {{ font-size: 15px; color: #1B4F8A; border-bottom: 2px solid #EAF2FB;
                   padding-bottom: 8px; margin-bottom: 16px; }}
    .cards {{ display: flex; gap: 16px; flex-wrap: wrap; }}
    .card {{ background: #F4F6F9; border-radius: 6px; padding: 14px 20px; min-width: 120px; }}
    .card .n {{ font-size: 28px; font-weight: bold; }}
    .card .l {{ font-size: 11px; color: #888; margin-top: 2px; text-transform: uppercase; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
    th {{ background: #1B4F8A; color: white; padding: 10px 14px; text-align: left; }}
    td {{ padding: 9px 14px; border-bottom: 1px solid #F0F0F0; }}
    tr:nth-child(even) td {{ background: #F8FBFF; }}
  </style>
</head>
<body>
  <div class="header">
    <h1>Data Quality Report</h1>
    <p>Generated: {now}  |  Total Records: {validation['total']}</p>
  </div>

  <div class="section">
    <h2>Validation Summary</h2>
    <div class="cards">
      <div class="card"><div class="n" style="color:#2980B9">{validation['total']}</div><div class="l">Total</div></div>
      <div class="card"><div class="n" style="color:#27AE60">{validation['valid']}</div><div class="l">Valid</div></div>
      <div class="card"><div class="n" style="color:#E74C3C">{validation['nulls']}</div><div class="l">Nulls</div></div>
      <div class="card"><div class="n" style="color:#E67E22">{validation['empty_strings']}</div><div class="l">Empty Strings</div></div>
      <div class="card"><div class="n" style="color:#8E44AD">{validation['duplicates']}</div><div class="l">Duplicates</div></div>
      <div class="card"><div class="n" style="color:{status_color}">{pass_rate}%</div><div class="l">Pass Rate</div></div>
    </div>
  </div>

  <div class="section">
    <h2>Column Statistics</h2>
    <table>
      <thead><tr><th>Column</th><th>Count</th><th>Nulls</th><th>Unique</th><th>Min</th><th>Max</th><th>Mean</th></tr></thead>
      <tbody>{stats_rows}</tbody>
    </table>
  </div>

  <div class="section">
    <h2>Data Preview (first 20 records)</h2>
    <table>
      <thead><tr>{preview_headers}</tr></thead>
      <tbody>{preview_rows}</tbody>
    </table>
  </div>
</body>
</html>"""

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html)
