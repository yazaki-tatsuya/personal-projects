import shutil
from pathlib import Path

import pytest

from governance.external_executor_converter import (
    GENERATED_OUTPUT_FILES,
    REVIEW_TEMPLATE_RELATIVE_PATH,
    main,
)


ROOT_DIR = Path(__file__).resolve().parent.parent
SAMPLE_INPUT_DIR = ROOT_DIR / "examples" / "external_executor" / "minimal_cline_run"
PROTECTED_OUTPUT_DIR = ROOT_DIR / "examples" / "governance" / "external_executor_import"


def _copy_sample_input_dir(tmp_path: Path, name: str = "external_input") -> Path:
    destination = tmp_path / name
    shutil.copytree(SAMPLE_INPUT_DIR, destination)
    return destination


def test_main_returns_zero_and_generates_expected_files(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    output_dir = tmp_path / "generated_governance_outputs"

    exit_code = main(["--input", str(SAMPLE_INPUT_DIR), "--output", str(output_dir)])

    captured = capsys.readouterr()
    actual_files = {path.name for path in output_dir.iterdir() if path.is_file()}

    assert exit_code == 0
    assert actual_files == set(GENERATED_OUTPUT_FILES)
    assert not (output_dir / REVIEW_TEMPLATE_RELATIVE_PATH).exists()
    assert "External executor run converted successfully." in captured.out
    assert "policy_decision.json" in captured.out
    assert "approval.json" in captured.out
    assert "Review template: not generated (default)" in captured.out
    assert "Error:" not in captured.err


def test_main_optionally_generates_review_template(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    output_dir = tmp_path / "generated_governance_outputs"

    exit_code = main(
        [
            "--input",
            str(SAMPLE_INPUT_DIR),
            "--output",
            str(output_dir),
            "--include-review-template",
        ]
    )

    captured = capsys.readouterr()
    review_template_path = output_dir / REVIEW_TEMPLATE_RELATIVE_PATH

    assert exit_code == 0
    assert review_template_path.is_file()
    assert "review/review_result_template.md" in captured.out
    assert "Review template: generated" in captured.out
    assert "Error:" not in captured.err


def test_main_returns_one_when_required_input_is_missing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    input_dir = _copy_sample_input_dir(tmp_path, name="missing_required_input")
    (input_dir / "executor_metadata.json").unlink()
    output_dir = tmp_path / "generated_governance_outputs"

    exit_code = main(["--input", str(input_dir), "--output", str(output_dir)])

    captured = capsys.readouterr()

    assert exit_code == 1
    assert "Error:" in captured.err
    assert "missing required input file" in captured.err or "input" in captured.err.lower()
    assert "converted successfully" not in captured.out


def test_main_uses_argparse_standard_behavior_when_arguments_are_missing(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit) as exc_info:
        main([])

    captured = capsys.readouterr()

    assert exc_info.value.code == 2
    assert "usage:" in captured.err.lower()


def test_main_returns_one_for_protected_manual_output_directory(
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = main(["--input", str(SAMPLE_INPUT_DIR), "--output", str(PROTECTED_OUTPUT_DIR)])

    captured = capsys.readouterr()

    assert exit_code == 1
    assert "Error:" in captured.err
    assert "manual normalization sample directory" in captured.err or "must not be" in captured.err
