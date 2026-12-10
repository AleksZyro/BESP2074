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

def test_summary_only_writes_results_without_the_full_tables(tmp_path, monkeypatch, capsys):
    start, _ = main.resolve_simulation_year_window()
    args = main.parse_args([
        "--summary-only", "--output-dir", str(tmp_path), "--end-year", str(start + 1),
        "--disable-shocks", "--seed", "summary-test",
    ])
    monkeypatch.setattr(main, "parse_args", lambda: args)

    def unwanted_table(_):
        pytest.fail("Summary output must not print detailed tables")

    monkeypatch.setattr(main, "print_country_year_results", unwanted_table)
    monkeypatch.setattr(main, "print_region_year_results", unwanted_table)
    main.main()
    assert (tmp_path / "latest.json").is_file()
    assert "Variation seed: summary-test" in capsys.readouterr().out

def test_identical_seed_and_inputs_produce_identical_exports(tmp_path, monkeypatch):
    start, _ = main.resolve_simulation_year_window()
    results = []
    parse_args = main.parse_args
    for directory in ("first", "second"):
        output = tmp_path / directory
        args = parse_args([
            "--summary-only", "--seed", "reproduction-test", "--end-year", str(start + 1),
            "--output-dir", str(output), "--archive-output",
        ])
        monkeypatch.setattr(main, "parse_args", lambda: args)
        main.main()
        latest = (output / "latest.json").read_bytes()
        assert (output / f"simulation_{start}_{start + 1}.json").read_bytes() == latest
        results.append(latest)

    assert results[0] == results[1]

def test_disabled_shocks_do_not_read_the_shock_file(tmp_path, monkeypatch):
    start, _ = main.resolve_simulation_year_window()
    args = main.parse_args([
        "--disable-shocks", "--summary-only", "--end-year", str(start + 1),
        "--output-dir", str(tmp_path), "--seed", "without-shocks",
    ])
    monkeypatch.setattr(main, "parse_args", lambda: args)

    def unexpected_read(_):
        pytest.fail("Disabled shocks must not read the shock definitions")

    monkeypatch.setattr(main, "load_shock_map", unexpected_read)
    main.main()
    assert (tmp_path / "latest.json").is_file()
