import json

import pytest

from besp.exporter import save_simulation_export_json


def test_failed_serialization_keeps_previous_dashboard_export(tmp_path):
    output = tmp_path / "latest.json"
    save_simulation_export_json({"version": "old"}, output)

    with pytest.raises(TypeError):
        save_simulation_export_json({"version": "new", "unserializable": object()}, output)

    assert json.loads(output.read_text(encoding="utf-8")) == {"version": "old"}
    assert list(tmp_path.iterdir()) == [output]

@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
def test_non_finite_result_does_not_replace_the_dashboard_json(tmp_path, value):
    output = tmp_path / "reports" / "latest.json"
    original = {"meta": {"scenario": "Vergleich – Čačak"}, "years": {}}
    save_simulation_export_json(original, output)
    before = output.read_bytes()

    with pytest.raises(ValueError):
        save_simulation_export_json({"years": {"2020-2021": {"value": value}}}, output)

    assert output.read_bytes() == before
    assert json.loads(before) == original
    assert list(output.parent.iterdir()) == [output]
