from envdoctor.core import check, parse_keys


def codes(text, example=None):
    return [i.code for i in check(text, example).issues]


def test_clean_file_scores_100():
    report = check("DATABASE_URL=postgres://localhost/app\nDEBUG=false\n")
    assert report.issues == []
    assert report.score == 100


def test_duplicate_key_is_error():
    assert "duplicate" in codes("A=1\nA=2\n")


def test_empty_and_placeholder():
    assert "empty" in codes("TOKEN=\n")
    assert "placeholder" in codes("API_KEY=changeme\n")


def test_invalid_key_and_no_equals():
    assert "invalid-key" in codes("1BAD=value\n")
    assert "no-equals" in codes("JUST_A_WORD\n")


def test_spaces_and_unquoted():
    assert "spaces-around-equals" in codes("NAME = value\n")
    assert "unquoted-space" in codes("GREETING=hello world\n")
    assert "inline-comment" in codes("COLOR=red # warm\n")
    assert codes('GREETING="hello world"\n') == []


def test_short_secret_warns_but_never_leaks_value():
    report = check("API_KEY=abc123\n")
    assert "short-secret" in [i.code for i in report.issues]
    assert all("abc123" not in i.message_en for i in report.issues)


def test_example_comparison():
    assert "missing" in codes("A=1\n", "A=\nB=\n")
    assert "extra" in codes("A=1\nC=3\n", "A=\n")


def test_export_prefix_and_comments_ok():
    assert codes("# comment\nexport A=1\n\nB=two\n") == []
    assert parse_keys("export A=1\n# x\nB=2\n") == ["A", "B"]


def test_bom_warns():
    assert "bom" in codes("\ufeffA=1\n")
