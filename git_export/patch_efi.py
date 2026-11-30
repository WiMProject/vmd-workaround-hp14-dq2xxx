import plistlib
import shutil
from pathlib import Path

CFG = Path(__file__).resolve().parent / "Results" / "EFI" / "OC" / "config.plist"
BACKUP = CFG.with_name("config.before-vmd.plist")

if BACKUP.exists():
    CFG.write_bytes(BACKUP.read_bytes())

data = plistlib.loads(CFG.read_bytes())
if not BACKUP.exists():
    shutil.copy2(CFG, BACKUP)

kexts = {
    e.get("BundlePath"): e
    for e in data["Kernel"]["Add"]
    if isinstance(e, dict) and "BundlePath" in e
}

for name, executable in (
    ("IntelVMD.kext", "IntelVMD"),
    ("NVMeFix.kext", "NVMeFix"),
):
    if name in kexts:
        continue
    data["Kernel"]["Add"].append({
        "Arch": "Any",
        "BundlePath": name,
        "Comment": "",
        "Enabled": True,
        "ExecutablePath": f"Contents/MacOS/{executable}",
        "MaxKernel": "",
        "MinKernel": "",
        "PlistPath": "Contents/Info.plist",
    })

props = data["DeviceProperties"]["Add"]
path = "PciRoot(0x0)/Pci(0xe,0x0)"
props.setdefault(path, {})["name"] = "VMD0"

data["Misc"]["Boot"]["Timeout"] = 0
data["Misc"]["Boot"]["HideAuxiliary"] = False

nvram = data["NVRAM"]["Add"]["7C436110-AB2A-4BBB-A880-FE41995C9F82"]
csr = nvram.get("csr-active-config", b"\x00" * 8)[:4]
value = int.from_bytes(csr, "little") | 0x803
nvram["csr-active-config"] = value.to_bytes(4, "little")
data["Misc"]["Security"]["SecureBootModel"] = "Disabled"

CFG.write_bytes(plistlib.dumps(data, fmt=plistlib.FMT_XML, sort_keys=False))
print("Patched:", CFG)
