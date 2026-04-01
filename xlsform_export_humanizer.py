from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

SENSITIVE_FIELDS = ["KEY", "deviceid"]
TRUE_VALUES = ["1", "1.0", "True", "TRUE"]
MULTI_SELECT_SEPARATOR = "; "


def detect_label_column(df: pd.DataFrame) -> str:
    for col in df.columns:
        if str(col).startswith("label"):
            return str(col)
    return "label"


def build_choice_maps(choices: pd.DataFrame) -> dict[str, dict[str, str]]:
    value_col = "name" if "name" in choices.columns else "value"
    label_col = detect_label_column(choices)
    choice_maps: dict[str, dict[str, str]] = {}

    for _, row in choices.iterrows():
        list_name = row.get("list_name")
        value = row.get(value_col)
        label = row.get(label_col)

        if pd.isna(list_name) or pd.isna(value) or pd.isna(label):
            continue

        choice_maps.setdefault(str(list_name), {})[str(value)] = str(label)

    return choice_maps


def build_question_to_list(survey: pd.DataFrame) -> dict[str, str]:
    question_to_list: dict[str, str] = {}

    for _, row in survey.iterrows():
        qtype = str(row.get("type", ""))
        name = row.get("name")

        if pd.isna(name):
            continue

        if qtype.startswith("select_multiple") or qtype.startswith("select_one"):
            parts = qtype.split()
            if len(parts) > 1:
                question_to_list[str(name)] = parts[-1]

    return question_to_list


def decode_response_value(value: object, choice_map: dict[str, str]) -> object:
    if pd.isna(value):
        return value

    values = str(value).split()
    labels = [choice_map.get(item, item) for item in values]
    return MULTI_SELECT_SEPARATOR.join(labels)


def add_label_columns(
    df: pd.DataFrame,
    survey: pd.DataFrame,
    choice_maps: dict[str, dict[str, str]],
) -> pd.DataFrame:
    for _, row in survey.iterrows():
        qtype = str(row.get("type", ""))
        field_name = row.get("name")

        if pd.isna(field_name):
            continue

        field_name = str(field_name)

        if field_name not in df.columns:
            continue

        if qtype.startswith("select_one") or qtype.startswith("select_multiple"):
            list_name = qtype.split()[-1]
            choice_map = choice_maps.get(list_name)

            if not choice_map:
                continue

            decoded_values = df[field_name].apply(
                lambda value: decode_response_value(value, choice_map)
            )
            df[field_name] = decoded_values

    return df

def build_rename_map(
    df: pd.DataFrame,
    survey: pd.DataFrame,
    choice_maps: dict[str, dict[str, str]],
    question_to_list: dict[str, str],
) -> dict[str, str]:
    rename_map: dict[str, str] = {}
    survey_label_col = detect_label_column(survey)

    for col in df.columns:
        if "_" not in col:
            continue

        parts = col.split("_")
        base_name = "_".join(parts[:-1])
        choice_value = parts[-1]
        list_name = question_to_list.get(base_name)

        if not list_name:
            continue

        choice_label = choice_maps.get(list_name, {}).get(choice_value)
        if not choice_label:
            continue

        question_row = survey[survey["name"] == base_name]
        if question_row.empty:
            continue

        question_label = question_row.iloc[0].get(survey_label_col)
        if pd.notna(question_label):
            rename_map[col] = f"{question_label} - {choice_label}"

    for _, row in survey.iterrows():
        field_name = row.get("name")
        label = row.get(survey_label_col)

        if pd.isna(field_name) or pd.isna(label):
            continue

        field_name = str(field_name)
        label = str(label).strip()

        if field_name in df.columns:
            rename_map[field_name] = label

    return rename_map


def make_unique_columns(columns: list[str]) -> list[str]:
    counts: dict[str, int] = {}
    unique_columns: list[str] = []

    for col in columns:
        current = counts.get(col, 0)
        if current == 0:
            unique_columns.append(col)
        else:
            unique_columns.append(f"{col}_{current}")
        counts[col] = current + 1

    return unique_columns


def normalize_expanded_binary_columns(df: pd.DataFrame) -> None:
    for index, col in enumerate(df.columns):
        if " - " not in col:
            continue

        normalized = (
            df.iloc[:, index]
            .astype(str)
            .str.strip()
            .isin(TRUE_VALUES)
            .map({True: "True", False: "False"})
            .astype(object)
        )
        df.isetitem(index, normalized)


def decode_xlsform_export(data_csv: str | Path, xlsform_file: str | Path) -> pd.DataFrame:
    df = pd.read_csv(data_csv)
    survey = pd.read_excel(xlsform_file, sheet_name="survey")
    choices = pd.read_excel(xlsform_file, sheet_name="choices")

    df = df.drop(columns=SENSITIVE_FIELDS, errors="ignore")

    choice_maps = build_choice_maps(choices)
    question_to_list = build_question_to_list(survey)

    df = add_label_columns(df, survey, choice_maps)

    rename_map = build_rename_map(df, survey, choice_maps, question_to_list)
    df = df.rename(columns=rename_map)
    df.columns = make_unique_columns([str(col) for col in df.columns])

    normalize_expanded_binary_columns(df)
    return df


def write_output(df: pd.DataFrame, output_path: str | Path) -> None:
    df.to_excel(output_path, index=False)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert XLSForm-based exports into human-readable spreadsheets."
    )
    parser.add_argument(
        "--data",
        default="examples/demo_data.csv",
        help="Path to the CSV export.",
    )
    parser.add_argument(
        "--form",
        default="examples/demo_form.xlsx",
        help="Path to the XLSForm workbook.",
    )
    parser.add_argument(
        "--output",
        default="decoded_full.xlsx",
        help="Path for the decoded workbook.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    df = decode_xlsform_export(args.data, args.form)
    write_output(df, args.output)

    print("Generated file:")
    print(f"- {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
