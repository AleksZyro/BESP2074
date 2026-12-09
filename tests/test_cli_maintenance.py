from pathlib import Path

import pytest

import main


def test_output_directory_defaults_to_existing_path():
    assert main.parse_args([]).output_dir == Path("output")


def test_output_directory_accepts_paths_with_spaces(tmp_path):
    output = tmp_path / "manual scenario"
    assert main.parse_args(["--output-dir", str(output)]).output_dir == output

def test_listing_scenarios_reads_from_the_requested_input_directory(tmp_path, monkeypatch, capsys):
    seen = []

    def load(path):
        seen.append(path)
        return {}

    args = main.parse_args(["--list-scenarios", "--data-dir", str(tmp_path)])
    monkeypatch.setattr(main, "parse_args", lambda: args)
    monkeypatch.setattr(main, "load_scenario_map", load)
    main.main()
    assert seen == [str(tmp_path)]
    assert "Available BESP2074 scenarios" in capsys.readouterr().out
