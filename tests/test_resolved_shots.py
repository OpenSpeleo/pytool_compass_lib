"""Report original shot annotations independently of deduplicated rendered legs."""

import pytest

from compass_lib.geojson import project_to_geojson
from compass_lib.loop_closure.presets import InverseLengthWeightedL1SpatialSolver
from compass_lib.models import NEVLocation
from compass_lib.project.models import LinkStation
from tests.test_section_colors import project
from tests.test_section_colors import section


@pytest.mark.parametrize("solver", [None, InverseLengthWeightedL1SpatialSolver])
def test_reversed_and_duplicate_shots_keep_native_destination_and_comments(solver):
    native = section(("B", "A"), ("B", "A"), ("A", "C"), ("A", "D"), name="Dive")
    native.shots[0].comment = "First !N!"
    native.shots[1].comment = "Second !S!"
    native.shots[2].excluded_from_plotting = True
    native.shots[3].excluded_from_all_processing = True
    source = project(native)
    resolved = []
    output = project_to_geojson(
        source, loop_closure=solver, on_resolved_shot=resolved.append
    )
    assert len(resolved) == 2
    anchor = next(
        f
        for f in output["features"]
        if f["geometry"]["type"] == "Point" and f["properties"]["name"] == "A"
    )
    for item in resolved:
        assert item.uuid is None
        assert (item.shot_id, item.from_id) == ("A", "B")
        assert item.namespace == ("synthetic.dat", "Dive")
        assert item.length_m == pytest.approx(3.048)
        assert item.azimuth == 90.0
        assert (item.longitude, item.latitude) == pytest.approx(
            anchor["geometry"]["coordinates"][:2], abs=1e-6
        )
    assert [item.comment for item in resolved] == ["First !N!", "Second !S!"]


def test_resolved_coordinates_follow_loop_closed_destination():
    source = project(section(("A", "B"), ("B", "C")))
    source.file_directives[0].link_stations[0].location = NEVLocation(
        easting=500000, northing=4400000, elevation=0, unit="m"
    )
    source.file_directives[0].link_stations.append(
        LinkStation(
            name="C",
            location=NEVLocation(
                easting=500008, northing=4400000, elevation=0, unit="m"
            ),
        )
    )
    resolved = []
    output = project_to_geojson(
        source,
        loop_closure=InverseLengthWeightedL1SpatialSolver,
        on_resolved_shot=resolved.append,
    )
    destinations = {
        f["properties"]["name"]: f["geometry"]["coordinates"][:2]
        for f in output["features"]
        if f["geometry"]["type"] == "Point"
    }
    assert len(resolved) == 2
    for item in resolved:
        assert (item.longitude, item.latitude) == pytest.approx(
            destinations[item.shot_id], abs=1e-6
        )
