# Greater Manchester inventory (31 December 2026)

What exists in Greater Manchester and how much of it has enough real data for its own page.
Data files are in `_build/data/inventory/`. All are open government data.

## Sources gathered

| File | Publisher | What it holds |
|---|---|---|
| `gm_count_points.csv`, `gm_aadf.csv` | Department for Transport, road traffic statistics | 1,731 traffic count points, yearly vehicle counts by type, 2000 to 2025 (24,739 rows) |
| `gm_collisions.csv` | Department for Transport, road safety data | 13,846 reported collisions, 2021 to 2025, with road number, speed limit, junction type, light and weather |
| `gm_names.csv` | Ordnance Survey Open Names | Every named road, place, station, school, college and hospital |

Not gathered: the OpenStreetMap extract and query service (junction layouts, tram stops, car parks, shops, retail parks).
Both hosts were allowed but the connection closed every time. Tram stop, car park and shop counts are therefore missing.

## What was counted

| Thing | Count | Has its own data? |
|---|---|---|
| Named roads | 44,622 | No. Only 13,846 collisions exist across all of them in five years, so most streets have none, and there are no traffic counts for them. |
| Numbered roads (A, B, M) with traffic counts and collisions | 159 | Yes: 25 years of traffic and five years of collisions each. 88 have 20 or more collisions. |
| Major road links between two junctions | 879 | Yes: each has its own yearly traffic counts. |
| Minor road count points | 852 | Partly: traffic counts, but most are unnamed in the data. |
| Postcode districts | 101 | Yes. 87 already have a page. |
| Postcode sectors | 435 | Partly: nearest centres and distances; collisions by area. |
| Towns, villages, suburbs, hamlets | 859 | Partly. About 190 already have pages. |
| Rail stations | 95 | Partly: location and approach roads. |
| Bus and coach stations | 25 | Weak. |
| Airports | 2 | Yes, as driving guides. |
| Hospitals | 37 | Partly. 14 already have a page. |
| Colleges and universities | about 70 | Partly. 49 student pages exist. |
| Secondary schools | about 200 | Weak: little to say beyond a price. |
| Small census areas with collisions | 1,644 | Data exists, but nobody searches by census area. Use it inside neighbourhood pages. |

## What this means for 10,000 pages

Pages that can each carry their own real figures: roughly 3,500 to 4,500 on top of what exists, giving a site of about
5,000 to 6,000. Reaching 10,000 would need a page for each ordinary named street, and the data shows those streets have
no figures of their own: no traffic counts and usually no recorded collisions. A street page would repeat the same
sentences with a different name, which is exactly what Google's scaled-content policy targets.

## Order of building, by strength of data

1. Numbered roads: 159, of which 43 already exist. Each gets a traffic graph and a collision table.
2. Road links: 879, grouped under their road.
3. Postcode districts not yet covered (14), then sectors (435).
4. Places not yet covered, largest first.
5. Stations and airports as driving guides.
6. Hospitals, colleges and universities not yet covered.
