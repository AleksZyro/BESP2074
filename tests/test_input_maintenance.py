import json
from types import SimpleNamespace

import pytest

from besp import loader


@pytest.mark.parametrize("payload", [{"code": "baseline"}, [None], "invalid"])
def test_invalid_input_record_shape_names_the_file(tmp_path, payload):
    file = tmp_path / "countries.json"
    file.write_text(json.dumps(payload), encoding="utf-8")

    with pytest.raises(ValueError, match=r"countries\.json: expected a JSON array of objects"):
        loader.load_json(file)


def test_empty_record_array_is_valid(tmp_path):
    file = tmp_path / "empty.json"
    file.write_text("[]", encoding="utf-8")
    assert loader.load_json(file) == []

def test_duplicate_scenario_codes_cannot_silently_replace_a_scenario(tmp_path, monkeypatch):
    monkeypatch.setattr(
        loader,
        "load_scenarios",
        lambda _: [SimpleNamespace(code="same"), SimpleNamespace(code="same")],
    )
    with pytest.raises(ValueError, match="duplicate scenario code 'same'"):
        loader.load_scenario_map(tmp_path)

def test_duplicate_shock_codes_cannot_silently_replace_a_definition(tmp_path, monkeypatch):
    first = SimpleNamespace(code="first")
    second = SimpleNamespace(code="second")
    monkeypatch.setattr(loader, "load_shocks", lambda _: [first, second])
    assert loader.load_shock_map(tmp_path) == {"first": first, "second": second}

    monkeypatch.setattr(loader, "load_shocks", lambda _: [first, second, first])
    with pytest.raises(ValueError, match="duplicate shock code 'first'"):
        loader.load_shock_map(tmp_path)

@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
def test_non_finite_indicator_has_an_explicit_warning(value):
    from besp.validation import append_range_warning

    warnings = []
    append_range_warning(warnings, "2024->2025 AA", "metric", value, 0, 100)
    assert warnings == ["2024->2025 AA: metric is not finite."]


def test_finite_out_of_range_indicator_retains_its_bounds():
    from besp.validation import append_range_warning

    warnings = []
    append_range_warning(warnings, "2024->2025 AA", "metric", 101, 0, 100)
    assert "outside [0.000, 100.000]" in warnings[0]
