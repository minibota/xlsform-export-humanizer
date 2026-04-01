# xlsform-export-humanizer

Convert XLSForm-based survey exports into human-readable spreadsheets.

This tool is useful when a CSV export from SurveyCTO, ODK, KoBoToolbox, or similar XLSForm-based tools is hard to read because it contains internal question IDs, coded `select_one` values, and expanded `select_multiple` columns.

It turns those exports into a spreadsheet that is easier to review, share, and analyze by:

- replacing internal field names with question labels
- decoding `select_one` and `select_multiple` values into labels
- expanding binary `select_multiple` columns into readable boolean columns
- removing sensitive fields such as `KEY` and `deviceid`

Compared with exports produced directly by SurveyCTO Desktop and similar tooling around ODK or KoBo, this project is narrower and simpler: it focuses on one job, which is turning an XLSForm-backed export into a single human-readable spreadsheet with descriptive headers.

## 30-Second Usage

If you already have a CSV export and its XLSForm:

```bash
pip install -r requirements.txt
python main.py --data path/to/data.csv --form path/to/form.xlsx --output decoded.xlsx
```

That writes `decoded.xlsx` in the current directory.

If you just want to see it working with the included synthetic demo:

```bash
python main.py
```

That uses:

- `examples/demo_data.csv`
- `examples/demo_form.xlsx`

## Before And After

The examples below use the same synthetic files included in `examples/`.

### Before

Raw export columns and values:

| instanceID | q1 | q2 | q2_a | q2_b | q2_c | notes |
| --- | --- | --- | --- | --- | --- | --- |
| uuid:instance-1 | 1 | a c | 1 | 0 | 1 | Demo record one |
| uuid:instance-2 | 0 | b | 0 | 1 | 0 | Demo record two |

Relevant XLSForm metadata:

| type | name | label |
| --- | --- | --- |
| select_one yes_no | q1 | Did the farm plant new trees last year? |
| select_multiple fruits | q2 | Which fruits were harvested? |
| text | notes | Enumerator notes |

| list_name | name | label |
| --- | --- | --- |
| yes_no | 1 | Yes |
| yes_no | 0 | No |
| fruits | a | Apple |
| fruits | b | Banana |
| fruits | c | Cherry, ripe |

### After

Decoded output:

| instanceID | Did the farm plant new trees last year? | Which fruits were harvested? | Which fruits were harvested? - Apple | Which fruits were harvested? - Banana | Which fruits were harvested? - Cherry, ripe | Enumerator notes |
| --- | --- | --- | --- | --- | --- | --- |
| uuid:instance-1 | Yes | Apple; Cherry, ripe | True | False | True | Demo record one |
| uuid:instance-2 | No | Banana | False | True | False | Demo record two |

Notes about the output:

- `select_one` and `select_multiple` main columns are decoded directly to labels
- `select_multiple` values are joined with `; ` to avoid ambiguity with commas inside labels
- expanded binary columns are normalized to `True` and `False`
- redundant `(label)` columns are omitted to keep the output easier to share

## Features

- works with XLSForm metadata from the `survey` and `choices` sheets
- supports `select_one`, `select_multiple`, and expanded binary columns
- tolerates mixed data types
- preserves `instanceID`
- removes `KEY` and `deviceid`
- generates a single complete decoded dataset

## Inputs

- `--data`: path to the CSV export
- `--form`: path to the XLSForm workbook
- `--output`: path for the decoded workbook

Defaults:

- `examples/demo_data.csv`
- `examples/demo_form.xlsx`
- `decoded_full.xlsx`

## Installation

Requirements:

- Python 3.10+
- `pandas`
- `openpyxl`

Install runtime dependencies:

```bash
pip install -r requirements.txt
```

For local development:

```bash
pip install -e ".[dev]"
```

## CLI

Run with explicit files:

```bash
python main.py --data exports/my_data.csv --form forms/my_form.xlsx --output decoded.xlsx
```

Or use the installed entry point:

```bash
xlsform-export-humanizer --data exports/my_data.csv --form forms/my_form.xlsx --output decoded.xlsx
```

## How It Works

1. Read the CSV export.
2. Read the XLSForm `survey` and `choices` sheets.
3. Build value-to-label mappings from the choices sheet.
4. Decode `select_one` and `select_multiple` responses.
5. Rename columns from internal names to human-readable labels.
6. Normalize expanded `select_multiple` columns to `True` and `False`.
7. Write the decoded workbook.

## Notes

- If the `choices` sheet uses `value` instead of `name`, the tool handles it automatically.

> [!WARNING]
> If duplicate labels occur, the tool makes the resulting column names unique.

## Data Safety

This tool is intended to reduce accidental sharing of internal question identifiers by replacing them with descriptive labels when available.

It always removes:

- `KEY`
- `deviceid`

It always keeps:

- `instanceID`

Real survey exports and XLSForms are ignored by default via `.gitignore`. Only the synthetic files in `examples/` are intended to be versioned.

## Development

Run the test suite:

```bash
pytest
```

CI runs the tests automatically on pushes and pull requests.

## Repository Files

- [CONTRIBUTING.md](/home/minibota/Code/cosa-surveycto-decode/CONTRIBUTING.md)
- [LICENSE](/home/minibota/Code/cosa-surveycto-decode/LICENSE)
- [CODE_OF_CONDUCT.md](/home/minibota/Code/cosa-surveycto-decode/CODE_OF_CONDUCT.md)
- [SECURITY.md](/home/minibota/Code/cosa-surveycto-decode/SECURITY.md)
- [CHANGELOG.md](/home/minibota/Code/cosa-surveycto-decode/CHANGELOG.md)
