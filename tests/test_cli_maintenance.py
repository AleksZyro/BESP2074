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

@pytest.mark.parametrize("requested", [2020, 2075])
def test_end_year_must_be_inside_the_simulation_window(monkeypatch, requested):
    monkeypatch.setattr(main, "detect_world_baseline_year", lambda _: 2020)
    with pytest.raises(SystemExit, match="2021 and 2074"):
        main.resolve_simulation_year_window(end_year=requested)


def test_end_year_can_shorten_a_run(monkeypatch):
    monkeypatch.setattr(main, "detect_world_baseline_year", lambda _: 2020)
    args = main.parse_args(["--end-year", "2021"])
    assert main.resolve_simulation_year_window(end_year=args.end_year) == (2020, 2021)
    assert main.resolve_simulation_year_window() == (2020, 2074)
