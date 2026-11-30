import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "SysReport" / "Report.json"
DST = ROOT / "SysReport" / "Report_no_vmd.json"
VMD_IDS = {"8086-9A0B", "8086-09AB"}

data = json.loads(SRC.read_text(encoding="utf-8"))
controllers = data.get("Storage Controllers", {})

removed = []
for name in list(controllers):
    if controllers[name].get("Device ID") in VMD_IDS:
        removed.append(name)
        del controllers[name]

if not removed:
    raise SystemExit("No VMD entries found; report already patched or unexpected format.")

bluetooth = data.pop("Bluetooth", None)
if bluetooth is not None:
    removed.append("Bluetooth section")

if not (ROOT / "SysReport" / "Report_original.json").exists():
    shutil.copy2(SRC, ROOT / "SysReport" / "Report_original.json")

DST.write_text(json.dumps(data, indent=4, ensure_ascii=False), encoding="utf-8")

print("Removed:", ", ".join(removed))
print("Written:", DST)
