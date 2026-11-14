# Resolved native shots

`project_to_geojson(..., on_resolved_shot=callback)` and
`convert_mak_to_geojson(..., on_resolved_shot=callback)` report original survey
shots with their solved native TO coordinates. They support annotation import
without treating rendered-leg UUIDs as source identities. The optional callback
does not change the GeoJSON output.

Each callback receives an immutable `compass_lib.ResolvedShot`: `uuid`,
`shot_id`, `from_id`, `namespace`, `length_m`, `azimuth`, `comment`,
`longitude`, and `latitude`. Compass has no native shot UUID, so `uuid` is
`None`. `shot_id` and `from_id` are the raw TO and FROM station names. The
namespace contains the normalized relative DAT path and survey name; an absent
survey name is the empty string. Paths normalize separators and relative path
components without changing case. Namespace names remain source data, so renames
need explicit application reconciliation. Repeated survey names or endpoint
pairs may be ambiguous; the library does not invent positional identifiers or
decide whether to merge them.

The full native shot comment is preserved. `length_m` converts native feet to
metres, and `azimuth` retains the recorded frontsight bearing before corrections
or reversal. Missing measurements remain `None`. WGS84 longitude/latitude comes
from the original TO station after the selected loop-closure solver. Emitted
GeoJSON coordinates may round to fewer decimal places.

The callback enumerates native source observations and joins them to solved
stations. It does not enumerate rendered legs: those may reverse orientation or
collapse repeated observations. Every eligible observation is reported,
including duplicates and shots without comments. X-excluded, P-excluded,
self-loop, and unresolved shots do not emit callbacks. Rendering options such as
`include_stations=False` do not suppress otherwise eligible source observations.

Callbacks run after the full feature collection is built, and their exceptions
propagate. Consumers should collect results and persist them only after
successful export/publication. Deduplication, deletion tombstones, and database
ownership belong to the application. The computed-survey-only
`survey_to_geojson` API has no native source observations and therefore has no
callback.

The additional pass is linear in native shots and only runs when requested;
coordinate transformations are cached by solved station position.
`tests/test_resolved_shots.py` verifies reversed traversal, duplicate
annotations, exclusions, native measurements, and loop-closed endpoint
placement.
