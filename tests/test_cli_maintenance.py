from pathlib import Path

import pytest

import main


def test_output_directory_defaults_to_existing_path():
    assert main.parse_args([]).output_dir == Path("output")


def test_output_directory_accepts_paths_with_spaces(tmp_path):
    output = tmp_path / "manual scenario"
    assert main.parse_args(["--output-dir", str(output)]).output_dir == output
