import plistlib
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "Results" / "EFI" / "OC"
DST = ROOT / "git_export" / "EFI" / "OC"

if DST.exists():
    shutil.rmtree(DST)

(DST / "ACPI").mkdir(parents=True, exist_ok=True)
shutil.copy2(SRC / "config.plist", DST / "config.plist")
for aml in (SRC / "ACPI").glob("*.aml"):
    shutil.copy2(aml, DST / "ACPI" / aml.name)

cfg = plistlib.loads((DST / "config.plist").read_bytes())
generic = cfg["PlatformInfo"]["Generic"]
generic["MLB"] = "REPLACE_WITH_MLB"
generic["SystemSerialNumber"] = "REPLACE_WITH_SERIAL"
generic["SystemUUID"] = "REPLACE_WITH_UUID"
generic["ROM"] = bytes(6)
(DST / "config.plist").write_bytes(plistlib.dumps(cfg, fmt=plistlib.FMT_XML, sort_keys=False))

plan = (ROOT / "HACKINTOSH_PLAN.md").read_text(encoding="utf-8")
plan = plan.replace(r"C:\Users\willy", r"C:\Users\<user>")
plan = plan.replace("MILATZY", "<host>")
(ROOT / "git_export" / "HACKINTOSH_PLAN.md").write_text(plan, encoding="utf-8")

for script in ("patch_report.py", "patch_efi.py"):
    shutil.copy2(ROOT / script, ROOT / "git_export" / script)

print("Sanitized export written to:", ROOT / "git_export")
