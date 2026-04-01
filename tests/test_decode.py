from pathlib import Path

import pandas as pd

from xlsform_export_humanizer import decode_xlsform_export, write_output


def create_fixture_files(tmp_path: Path) -> tuple[Path, Path]:
    data = pd.DataFrame(
        [
            {
                "KEY": "uuid:123",
                "deviceid": "abc",
                "instanceID": "uuid:inst-1",
                "q1": "1",
                "q2": "a c",
                "q2_a": 1,
                "q2_b": 0,
                "q2_c": 1.0,
            }
        ]
    )
    survey = pd.DataFrame(
        [
            {"type": "select_one yes_no", "name": "q1", "label": "Question 1"},
            {"type": "select_multiple fruits", "name": "q2", "label": "Question 2"},
        ]
    )
    choices = pd.DataFrame(
        [
            {"list_name": "yes_no", "name": "1", "label": "Yes"},
            {"list_name": "yes_no", "name": "0", "label": "No"},
            {"list_name": "fruits", "name": "a", "label": "Apple"},
            {"list_name": "fruits", "name": "b", "label": "Banana"},
            {"list_name": "fruits", "name": "c", "label": "Cherry"},
        ]
    )

    data_path = tmp_path / "data.csv"
    form_path = tmp_path / "form.xlsx"

    data.to_csv(data_path, index=False)
    with pd.ExcelWriter(form_path) as writer:
        survey.to_excel(writer, sheet_name="survey", index=False)
        choices.to_excel(writer, sheet_name="choices", index=False)

    return data_path, form_path


def test_decode_outputs_labels_and_expanded_columns(tmp_path: Path) -> None:
    data_path, form_path = create_fixture_files(tmp_path)

    decoded_df = decode_xlsform_export(data_path, form_path)

    assert "KEY" not in decoded_df.columns
    assert "deviceid" not in decoded_df.columns
    assert "Question 1" in decoded_df.columns
    assert decoded_df.loc[0, "Question 1"] == "Yes"
    assert decoded_df.loc[0, "Question 2"] == "Apple; Cherry"
    assert decoded_df.loc[0, "Question 2 - Apple"] == "True"
    assert decoded_df.loc[0, "Question 2 - Banana"] == "False"
    assert decoded_df.loc[0, "Question 2 - Cherry"] == "True"

def test_write_output_creates_excel_file(tmp_path: Path) -> None:
    data_path, form_path = create_fixture_files(tmp_path)
    decoded_df = decode_xlsform_export(data_path, form_path)

    output_path = tmp_path / "decoded_full.xlsx"
    write_output(decoded_df, output_path)

    assert output_path.exists()


def test_duplicate_labels_are_made_unique(tmp_path: Path) -> None:
    data = pd.DataFrame(
        [
            {
                "instanceID": "uuid:inst-1",
                "q1": "1",
                "q3": "0",
            }
        ]
    )
    survey = pd.DataFrame(
        [
            {"type": "select_one yes_no", "name": "q1", "label": "Repeated"},
            {"type": "select_one yes_no", "name": "q3", "label": "Repeated"},
        ]
    )
    choices = pd.DataFrame(
        [
            {"list_name": "yes_no", "name": "1", "label": "Yes"},
            {"list_name": "yes_no", "name": "0", "label": "No"},
        ]
    )

    data_path = tmp_path / "data.csv"
    form_path = tmp_path / "form.xlsx"

    data.to_csv(data_path, index=False)
    with pd.ExcelWriter(form_path) as writer:
        survey.to_excel(writer, sheet_name="survey", index=False)
        choices.to_excel(writer, sheet_name="choices", index=False)

    decoded_df = decode_xlsform_export(data_path, form_path)

    assert "Repeated" in decoded_df.columns
    assert "Repeated_1" in decoded_df.columns
