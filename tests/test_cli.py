from pathlib import Path

from workflowforge.cli import main


def test_cli_writes_json_report(tmp_path: Path):
    source = tmp_path / "context.txt"
    output = tmp_path / "report.json"
    source.write_text(
        "Operations manually checks invoices every week and waits for approval.",
        encoding="utf-8",
    )

    code = main(["analyse", str(source), "--out", str(output)])

    assert code == 0
    assert output.exists()
    assert "opportunities" in output.read_text(encoding="utf-8")

