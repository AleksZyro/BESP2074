import json
import tempfile
from dataclasses import asdict
from pathlib import Path

from besp.models import (
    CountryYearResult,
    RegionYearResult,
    ShockEvent,
    SimulationScenario,
)


def build_simulation_export(
    start_year: int,
    end_year: int,
    country_results: list[CountryYearResult],
    region_results: list[RegionYearResult],
    warning_count: int = 0,
    scenario: SimulationScenario | None = None,
    variation_seed: str = "baseline-2020",
    shock_events: list[ShockEvent] | None = None,
    shocks_enabled: bool = True,
    baseline_year: int | None = None,
) -> dict:
    years: dict[str, dict[str, list[dict]]] = {}

    for result in country_results:
        year_key = f"{result.start_year}-{result.end_year}"
        years.setdefault(year_key, {"countries": [], "regions": []})
        years[year_key]["countries"].append(asdict(result))

    for result in region_results:
        year_key = f"{result.start_year}-{result.end_year}"
        years.setdefault(year_key, {"countries": [], "regions": []})
        years[year_key]["regions"].append(asdict(result))

    serialized_shock_events = [
        asdict(event) for event in (shock_events or [])
    ]

    return {
        "meta": {
            "start_year": start_year,
            "end_year": end_year,
            "baseline_year": baseline_year if baseline_year is not None else start_year,
            "warning_count": warning_count,
            "scenario": {
                "code": scenario.code if scenario else "baseline",
                "name": scenario.name if scenario else "Baseline continuity",
                "description": scenario.description if scenario else "Reference path.",
                "variation_seed": variation_seed,
            },
            "shocks": {
                "enabled": shocks_enabled,
                "event_count": len(serialized_shock_events),
            },
            "state_model": {
                "phase": "10.1",
                "version": "dynamic_baseline_social_metrics_editor_v1",
            },
        },
        "shock_events": serialized_shock_events,
        "years": years,
    }


def save_simulation_export_json(export_data: dict, output_path: str | Path) -> None:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, prefix=f".{path.name}.",
            suffix=".tmp", delete=False,
        ) as file:
            temporary_path = Path(file.name)
            json.dump(export_data, file, indent=2, ensure_ascii=False, allow_nan=False)
        temporary_path.replace(path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
