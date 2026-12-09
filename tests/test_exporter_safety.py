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
