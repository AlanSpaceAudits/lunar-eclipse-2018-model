# 2018 lunar eclipse: model rebuild

A rebuild of the AutoCAD model in the video *Autocad model of 2018 eclipse proves ball earth math wrong* (Hillbilly EDU, 2026), for the total lunar eclipse of 27 July 2018.

Report: [`2018_Lunar_Eclipse_Model_Rebuild.pdf`](2018_Lunar_Eclipse_Model_Rebuild.pdf)

## Result

- The four landmarks in the video's AutoCAD drawing are turned 126° from their places on the Moon. That one turn reproduces the drawing in all four views.
- With the landmarks in place, the model agrees with the video's "real world" panels to 0.3° at all seven sites.
- Two models, one from geocentric tables (angles only) and one from heliocentric positions in km, give the same lunar tilt to 0.03°.

## Files

| File | What it is |
|---|---|
| `ephem/`, `geocentric_tables.json` | Geocentric Moon (ELP 2000-82B, from the conceptual_flat_earth_model project): RA, Dec, horizontal parallax |
| `model_geocentric.py` | Model A: angles only, no distance |
| `model_heliocentric.py` | Model B: Sun at the origin, km, JPL DE421 |
| `sites.py`, `export_scene.py`, `scene.json` | Cameras, instants, landmarks, and the vectors for 3D and CAD |
| `blender_build.py`, `eclipse_2018_full_scale.blend`, `renders/` | 3D build and camera views |
| `cad_sheets.py`, `cad/` | CADCraft sheets (DXF, DWG, SVG) and measured angles |
| `dxf3d.py`, `cad/eclipse_2018_full_scale_3D_km.dxf` | Full-scale 3D model for AutoCAD, with a named UCS for each camera |
| `check_renders.py` | Checks the rendered pixels against both models |
| `build_pdf.py` | Builds the report |
| `calc.py`, `cad.py`, `build.py`, `2018_Lunar_Eclipse_AutoCAD_Video_Claim_Check.html` | First claim check and the measurement of the video frames |

## Build

Needs Node, Blender 5.3, CADCraft 0.21, Chromium and Python 3 with numpy, skyfield, ezdxf and Pillow. Put `de421.bsp`, `moon_pa_de421_1900-2050.bpc`, `moon_080317.tf` and `pck00008.tpc` (NAIF) in `kernels/`.

```sh
node ephem/tables.mjs 2018-07-27T20:21:43.5Z 2018-07-27T20:21:45Z 2018-07-27T20:48:39Z 2018-07-27T20:01:00Z 2018-07-27T20:17:00Z 2018-07-27T20:50:30Z 2023-03-07T10:00:00Z > geocentric_tables.json
python export_scene.py
blender -b --factory-startup -P blender_build.py -- 900
python check_renders.py
python cad_sheets.py
python dxf3d.py
python build_pdf.py
```

## Credits

Eclipse values: F. Espenak, NASA GSFC. Lunar series: M. Chapront-Touzé and J. Chapront, ported by V. Rasanen. Lunar map: NASA CGI Moon Kit. Land outlines: Natural Earth. Video frames: Hillbilly EDU and timeanddate.com, for analysis.
