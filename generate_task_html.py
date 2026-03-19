#!/usr/bin/env python3

import csv
import html
from pathlib import Path


INPUT_CSV = Path("project_tasks.csv")
OUTPUT_HTML = Path("project_tasks.html")
TITLE = "EC.716 Project Task List"


def load_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def render_html(rows: list[dict[str, str]], source_name: str) -> str:
    headers = list(rows[0].keys()) if rows else []

    thead = "".join(
        f'<th onclick="sortTable({i})" data-type="{column_type(header)}">{html.escape(header)}</th>'
        for i, header in enumerate(headers)
    )

    body_rows = []
    for row in rows:
        cells = []
        for header in headers:
            value = row.get(header, "")
            cells.append(f"<td>{html.escape(value)}</td>")
        body_rows.append(f"<tr>{''.join(cells)}</tr>")

    tbody = "\n".join(body_rows)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(TITLE)}</title>
  <style>
    :root {{
      --bg: #f4f1e8;
      --panel: #fffdf8;
      --text: #1f2933;
      --muted: #5b6874;
      --line: #d7d0c2;
      --accent: #0f766e;
      --accent-2: #b45309;
      --header: #16324f;
    }}

    * {{
      box-sizing: border-box;
    }}

    body {{
      margin: 0;
      font-family: Georgia, "Times New Roman", serif;
      background:
        radial-gradient(circle at top left, rgba(15, 118, 110, 0.10), transparent 28%),
        radial-gradient(circle at top right, rgba(180, 83, 9, 0.08), transparent 25%),
        linear-gradient(180deg, #f7f3ea 0%, var(--bg) 100%);
      color: var(--text);
    }}

    main {{
      width: 100%;
      margin: 0;
      padding: 40px 24px 56px;
    }}

    h1 {{
      margin: 0 0 8px;
      font-size: clamp(2rem, 4vw, 3.2rem);
      line-height: 1.05;
      color: var(--header);
    }}

    p {{
      margin: 0;
      color: var(--muted);
      max-width: 72ch;
      font-size: 1rem;
    }}

    .panel {{
      margin-top: 24px;
      background: color-mix(in srgb, var(--panel) 92%, white 8%);
      border: 1px solid var(--line);
      border-radius: 18px;
      overflow: hidden;
      box-shadow: 0 18px 40px rgba(22, 50, 79, 0.08);
    }}

    .table-wrap {{
      overflow: auto;
    }}

    table {{
      width: 100%;
      border-collapse: collapse;
      min-width: 1200px;
    }}

    thead {{
      background: linear-gradient(90deg, #16324f 0%, #234d6d 100%);
      color: #fff;
    }}

    th, td {{
      padding: 12px 14px;
      border-bottom: 1px solid var(--line);
      text-align: left;
      vertical-align: top;
    }}

    th {{
      position: sticky;
      top: 0;
      cursor: pointer;
      user-select: none;
      white-space: nowrap;
      font-size: 0.95rem;
    }}

    th:hover {{
      background: rgba(255, 255, 255, 0.08);
    }}

    th.sorted-asc::after {{
      content: " ▲";
      color: #c7f9f2;
    }}

    th.sorted-desc::after {{
      content: " ▼";
      color: #ffd7aa;
    }}

    tbody tr:nth-child(even) {{
      background: rgba(22, 50, 79, 0.03);
    }}

    tbody tr:hover {{
      background: rgba(15, 118, 110, 0.08);
    }}

    td {{
      font-size: 0.96rem;
      line-height: 1.4;
    }}

    .meta {{
      margin-top: 10px;
      font-size: 0.92rem;
      color: var(--muted);
    }}

    @media (max-width: 720px) {{
      main {{
        padding: 28px 14px 40px;
      }}

      th, td {{
        padding: 10px 12px;
      }}
    }}
  </style>
</head>
<body>
  <main>
    <h1>{html.escape(TITLE)}</h1>
    <p>Generated from <code>{html.escape(source_name)}</code>. Click any column header to sort.</p>
    <div class="meta">This table is intended to be regenerated from the CSV whenever tasks are updated.</div>
    <section class="panel">
      <div class="table-wrap">
        <table id="task-table">
          <thead>
            <tr>{thead}</tr>
          </thead>
          <tbody>
            {tbody}
          </tbody>
        </table>
      </div>
    </section>
  </main>
  <script>
    const sortState = {{}};

    function normalizeValue(value, type) {{
      const text = value.trim().toLowerCase();
      if (type === "priority") {{
        const order = {{ high: 0, medium: 1, low: 2 }};
        return order[text] ?? 99;
      }}
      if (type === "task-id") {{
        const match = text.match(/(\\d+)$/);
        return match ? Number(match[1]) : Number.MAX_SAFE_INTEGER;
      }}
      return text;
    }}

    function clearHeaderState(headers) {{
      headers.forEach((header) => {{
        header.classList.remove("sorted-asc", "sorted-desc");
      }});
    }}

    function sortTable(columnIndex) {{
      const table = document.getElementById("task-table");
      const tbody = table.tBodies[0];
      const headers = Array.from(table.tHead.rows[0].cells);
      const header = headers[columnIndex];
      const type = header.dataset.type || "text";
      const rows = Array.from(tbody.rows);
      const direction = sortState[columnIndex] === "asc" ? "desc" : "asc";

      rows.sort((a, b) => {{
        const aValue = normalizeValue(a.cells[columnIndex].innerText, type);
        const bValue = normalizeValue(b.cells[columnIndex].innerText, type);

        if (aValue < bValue) return direction === "asc" ? -1 : 1;
        if (aValue > bValue) return direction === "asc" ? 1 : -1;
        return 0;
      }});

      clearHeaderState(headers);
      header.classList.add(direction === "asc" ? "sorted-asc" : "sorted-desc");
      sortState[columnIndex] = direction;
      rows.forEach((row) => tbody.appendChild(row));
    }}
  </script>
</body>
</html>
"""


def column_type(header: str) -> str:
    normalized = header.strip().lower()
    if normalized == "priority":
        return "priority"
    if normalized == "task id":
        return "task-id"
    return "text"


def main() -> None:
    rows = load_rows(INPUT_CSV)
    html_text = render_html(rows, INPUT_CSV.name)
    OUTPUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Wrote {OUTPUT_HTML}")


if __name__ == "__main__":
    main()
