# envdoctor

Diagnose a `.env` file before it breaks your app. Zero dependencies,
and **secret values are never printed** — only key names and line numbers.

```bash
pip install envdoctor-py
envdoctor              # checks ./.env
envdoctor .env.production --example .env.example
envdoctor --lang id    # report in Indonesian
envdoctor --json       # machine-readable, for CI
```

## What it catches

- **Duplicate keys** — the last value silently wins in most parsers
- **Empty values** and leftover **placeholders** (`changeme`, `your-key-here`, …)
- **Missing keys** compared to `.env.example`, and extra keys that may be typos
- Invalid variable names, lines without `=`, spaces around `=`
- Unquoted values with spaces or ` #` (truncated as an inline comment)
- Secret-looking keys (`*_KEY`, `*_TOKEN`, `*_SECRET`, …) with suspiciously short values
- UTF-8 BOM at the start of the file

Exit code is `1` when any error is found, so it drops straight into CI:

```bash
envdoctor --example .env.example || echo "fix your .env first"
```

## Example

```console
$ envdoctor --lang id
WARN  line 2: API_KEY masih berisi nilai contoh/placeholder
WARN  line 3: ada spasi di sekitar '=', sebagian parser menyimpannya ke nilai
ERROR line 4: API_KEY didefinisikan lagi (pertama di baris 2); nilai terakhir yang diam-diam dipakai
WARN  line 4: API_KEY terlihat seperti rahasia tapi hanya 6 karakter
WARN  line 5: nilai mengandung spasi tapi tidak diapit tanda kutip

Skor 65/100 — 5 kunci, 1 error, 4 peringatan.
```

## Python API

```python
from envdoctor import check

report = check(open(".env").read(), open(".env.example").read())
print(report.score, [issue.code for issue in report.errors])
```

## License

MIT — Zainal Nuzuli
