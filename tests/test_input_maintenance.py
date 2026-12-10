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
