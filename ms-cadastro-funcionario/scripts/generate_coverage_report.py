"""Generate the Portuguese HTML summary from coverage.py's XML report."""

from __future__ import annotations

import html
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "coverage.xml"
DESTINATION = ROOT / "RELATORIO_COBERTURA.html"


def main() -> None:
    if not SOURCE.is_file():
        raise SystemExit(f"Arquivo de cobertura não encontrado: {SOURCE}")

    coverage = ET.parse(SOURCE).getroot()
    files: list[tuple[str, int, int, int, float]] = []
    for item in coverage.findall(".//class"):
        filename = "app/" + item.attrib["filename"].replace("\\", "/")
        lines = item.findall("./lines/line")
        statements = len(lines)
        covered = sum(int(line.attrib.get("hits", "0")) > 0 for line in lines)
        missing = statements - covered
        rate = covered / statements * 100 if statements else 100.0
        files.append((filename, statements, covered, missing, rate))

    files.sort(key=lambda item: item[0].casefold())
    statements = sum(item[1] for item in files)
    covered = sum(item[2] for item in files)
    missing = statements - covered
    coverage_rate = covered / statements * 100 if statements else 0.0
    statements_display = f"{statements:,}".replace(",", ".")
    covered_display = f"{covered:,}".replace(",", ".")
    missing_display = f"{missing:,}".replace(",", ".")

    rows = "\n".join(
        "<tr>"
        f"<td><code>{html.escape(filename)}</code></td>"
        f"<td>{count}</td><td>{file_covered}</td><td>{file_missing}</td>"
        f"<td>{rate:.1f}%</td></tr>"
        for filename, count, file_covered, file_missing, rate in files
    )

    document = f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Relatório de cobertura de testes</title>
<style>
:root {{ font-family: 'Segoe UI',Arial,sans-serif; color:#17212b; background:#f4f6f8; }}
* {{ box-sizing:border-box; }} body {{ margin:0; padding:2rem 1rem; }}
main {{ max-width:1100px; margin:auto; }} h1 {{ margin-bottom:.35rem; }}
.muted {{ color:#586574; }} .summary {{ display:flex; gap:1rem; flex-wrap:wrap; margin:1.5rem 0; }}
.card {{ background:#fff; border:1px solid #dce2e8; border-radius:10px; padding:1rem; min-width:165px; }}
.card strong {{ display:block; font-size:1.5rem; }} .card span {{ color:#586574; }}
.note {{ background:#fff7df; border:1px solid #ead9a4; border-radius:8px; padding:.85rem 1rem; margin:1rem 0; }}
.table-wrap {{ overflow:auto; background:white; border:1px solid #dce2e8; border-radius:10px; }}
table {{ border-collapse:collapse; width:100%; min-width:760px; }}
th,td {{ text-align:left; padding:.7rem .85rem; border-bottom:1px solid #e5e9ed; }}
th {{ background:#eef2f5; position:sticky; top:0; }} td:not(:first-child) {{ font-variant-numeric:tabular-nums; }}
tbody tr:hover {{ background:#f8fafb; }} code {{ font-size:.9rem; }}
</style></head><body><main>
<h1>Relatório de cobertura de testes</h1>
<p class="muted">Fonte: coverage.xml · Arquivos: {len(files)}</p>
<section class="summary">
<div class="card"><strong>{statements_display}</strong><span>Linhas executáveis consideradas</span></div>
<div class="card"><strong>{covered_display}</strong><span>Linhas cobertas</span></div>
<div class="card"><strong>{missing_display}</strong><span>Linhas sem cobertura</span></div>
<div class="card"><strong>{coverage_rate:.1f}%</strong><span>Cobertura geral</span></div>
</section>
<p class="note"><strong>Como ler:</strong> uma linha coberta foi executada durante a suíte. Cobertura mede execução, não garante que o comportamento esteja correto. Linhas excluídas não são informadas pelo coverage.xml.</p>
<div class="table-wrap"><table><thead><tr><th>Arquivo</th><th>Linhas consideradas</th><th>Cobertas</th><th>Sem cobertura</th><th>Cobertura</th></tr></thead><tbody>
{rows}
</tbody></table></div>
</main></body></html>"""
    DESTINATION.write_text(document, encoding="utf-8")
    print(f"Relatório gerado: {DESTINATION}")
    print(
        f"Cobertura: {covered}/{statements} linhas, "
        f"{coverage_rate:.1f}% ({missing} sem cobertura)."
    )


if __name__ == "__main__":
    main()
