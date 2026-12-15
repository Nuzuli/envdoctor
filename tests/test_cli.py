import json

from envdoctor.cli import main


def test_cli_clean_file_exit_0(tmp_path, capsys):
    env = tmp_path / ".env"
    env.write_text("A=1\nB=two\n", encoding="utf-8")
    assert main([str(env)]) == 0
    assert "100/100" in capsys.readouterr().out


def test_cli_errors_exit_1_and_indonesian(tmp_path, capsys):
    env = tmp_path / ".env"
    env.write_text("TOKEN=\nTOKEN=\n", encoding="utf-8")
    assert main([str(env), "--lang", "id"]) == 1
    out = capsys.readouterr().out
    assert "Skor" in out and "kosong" in out


def test_cli_json_and_example(tmp_path, capsys):
    env = tmp_path / ".env"
    example = tmp_path / ".env.example"
    env.write_text("A=1\n", encoding="utf-8")
    example.write_text("A=\nB=\n", encoding="utf-8")
    assert main([str(env), "--example", str(example), "--json"]) == 1
    data = json.loads(capsys.readouterr().out)
    assert data["issues"][0]["code"] == "missing"


def test_cli_missing_file_exit_2(tmp_path):
    assert main([str(tmp_path / "nope.env")]) == 2
