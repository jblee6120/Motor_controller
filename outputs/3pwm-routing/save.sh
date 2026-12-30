set -eu
# Run from repository root, KiCad 10 macOS
O=outputs/3pwm-routing
L=$O/board/RevA_3PWM_layout_G0
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
"$K" sch erc -o "$O/ERC.rpt" "$L.kicad_sch"
"$K" sch export netlist --format kicadxml -o "$O/netlist.xml" "$L.kicad_sch"
"$K" pcb drc --refill-zones --schematic-parity --format json -o "$O/drc.json" "$L.kicad_pcb"
"$PY" "$O/audit.py" > "$O/checks.txt"
"$PY" "$O/groups_check.py" > "$O/groups.txt"
"$PY" "$O/power_check.py" > "$O/power.txt"
python3 "$O/view.py"
python3 - <<'PY'
from pathlib import Path
import json
o=Path('outputs/3pwm-routing')
x=o/'netlist.xml'
x.write_text(x.read_text().replace(str(Path.cwd())+'/', ''))
v=json.loads((o/'drc.json').read_text())
assert not any(v[q] for q in ('violations','unconnected_items','schematic_parity'))
assert 'Errors 0  Warnings 0' in (o/'ERC.rpt').read_text()
PY
