"""Generate a standalone HTML report from SonarQube's issues JSON export."""

import html
import json
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "sonar-issues.json"
DESTINATION = ROOT / "RELATORIO_SONAR.html"


def main() -> None:
    data = json.loads(SOURCE.read_text(encoding="utf-8-sig"))
    issues = data.get("issues", [])
    severities = Counter(issue.get("severity", "UNKNOWN") for issue in issues)
    statuses = Counter(issue.get("status", "UNKNOWN") for issue in issues)

    rows = []
    for issue in issues:
        component = issue.get("component", "").split(":", 1)[-1]
        line = issue.get("line", "—")
        rows.append(
            "<tr>"
            f"<td><span class='badge {html.escape(issue.get('severity', '').lower())}'>"
            f"{html.escape(issue.get('severity', '—'))}</span></td>"
            f"<td>{html.escape(issue.get('rule', '—'))}</td>"
            f"<td><code>{html.escape(component)}:{html.escape(str(line))}</code></td>"
            f"<td>{html.escape(issue.get('message', '—'))}</td>"
            f"<td>{html.escape(issue.get('status', '—'))}</td>"
            f"<td>{html.escape(issue.get('effort', '—'))}</td>"
            "</tr>"
        )

    cards = "".join(
        f"<article><strong>{count}</strong><span>{html.escape(label)}</span></article>"
        for label, count in (
            ("Achados", len(issues)),
            ("Críticos", severities.get("CRITICAL", 0)),
            ("Abertos", statuses.get("OPEN", 0)),
            ("Esforço estimado", f"{data.get('effortTotal', '—')} min"),
        )
    )

    document = f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Relatório SonarQube — Cadastro de Funcionários</title>
<style>
:root {{ font-family: "Segoe UI", Arial, sans-serif; color: #17212b; background: #f4f6f8; }}
* {{ box-sizing: border-box; }} body {{ margin: 0; padding: 2rem 1rem; }}
main {{ max-width: 1200px; margin: auto; }} h1 {{ margin-bottom: .35rem; }}
.muted {{ color: #586574; }} .cards {{ display: grid; grid-template-columns: repeat(auto-fit,minmax(150px,1fr)); gap: 1rem; margin: 1.5rem 0; }}
article {{ background: white; border: 1px solid #dce2e8; border-radius: 10px; padding: 1rem; display: grid; gap: .3rem; }}
article strong {{ font-size: 1.7rem; }} article span {{ color: #586574; }}
.table-wrap {{ overflow-x: auto; background: white; border: 1px solid #dce2e8; border-radius: 10px; }}
table {{ width: 100%; border-collapse: collapse; min-width: 850px; }} th,td {{ text-align: left; padding: .8rem; border-bottom: 1px solid #e5e9ed; vertical-align: top; }}
th {{ background: #eef2f5; }} code {{ white-space: nowrap; }} .badge {{ padding: .2rem .45rem; border-radius: 5px; font-size: .78rem; font-weight: 700; }}
.critical {{ color: #8c1d18; background: #fde8e7; }} .major {{ color: #754600; background: #fff0cf; }}
footer {{ margin-top: 1rem; color: #586574; font-size: .9rem; }}
</style></head><body><main>
<h1>Relatório de achados do SonarQube</h1>
<p class="muted">Projeto: {html.escape(data.get('issues', [{}])[0].get('project', 'ms-cadastro-funcionario') if issues else 'ms-cadastro-funcionario')} · Fonte: sonar-issues.json</p>
<section class="cards">{cards}</section>
<h2>Achados registrados</h2><div class="table-wrap"><table>
<thead><tr><th>Severidade</th><th>Regra</th><th>Arquivo e linha</th><th>Mensagem</th><th>Status</th><th>Esforço</th></tr></thead>
<tbody>{''.join(rows) if rows else '<tr><td colspan="6">Nenhum achado encontrado.</td></tr>'}</tbody>
</table></div><footer>Relatório gerado a partir da exportação local do SonarQube.</footer>
</main></body></html>"""
    DESTINATION.write_text(document, encoding="utf-8")
    print(f"Relatório gerado: {DESTINATION}")


if __name__ == "__main__":
    main()
