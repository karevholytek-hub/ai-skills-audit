---
name: cad-dims
description: >-
  Use when the user sends CAD files (DWG, DXF, STEP/STP, KOMPAS CDW) and you
  need sizes, dimensions, title-block text or part lists — prints compact facts
  (dimension values, texts, layers, extents, STEP products and approximate bbox)
  without building tools from source again.
---
# cad-dims

Script: `/workspace/toolkit/cad-dims/cad_inspect.py` (ezdxf is installed; LibreDWG `dwg2dxf` is already built at `<toolchain>/libredwg-0.14/programs/dwg2dxf`).
- `cad_inspect.py drawing.dwg` converts DWG to DXF and prints units, extents, layers, every DIMENSION (measured value and any text override), TEXT/MTEXT/attributes, and block inserts.
- `cad_inspect.py part.step` prints the schema, originating CAD, PRODUCT names (parts), the unit, and the approximate bbox (an upper bound; it includes placement points).
- `.cdw/.m3d` (KOMPAS) can't be read on Linux. Ask the user for a DXF/DWG, STEP or PDF export.

## Rules
- Trust DIMENSION values and written texts over measured geometry. Drawings are often scaled into a sheet.
- For exact per-part bboxes, volumes and wall thickness of STEP you need OpenCascade. Create a shared venv once (`/workspace/.venvs/cad` with `cadquery-ocp`) and note it here. Don't apt-install FreeCAD or compile LibreDWG per task.
- To see a drawing: `dwg2SVG` (same folder) or the DXF with ezdxf's matplotlib drawing add-on. Render to PNG and look at it once.
