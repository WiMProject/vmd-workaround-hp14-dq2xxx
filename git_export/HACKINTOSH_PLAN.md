# Rencana Hackintosh — HP Laptop 14-dq2xxx

## Hardware

- CPU: Intel Core i3-1125G4 (Tiger Lake, 11th gen)
- iGPU: Intel UHD Graphics, device `0x9A78`
- RAM: 8 GB
- NVMe: Samsung PM981 `MZVLQ256HAJD`, 256 GB
- WiFi: Realtek RTL8822CE
- Audio: Realtek ALC236
- BIOS: AMI `F.38`, UEFI, Secure Boot **Off**
- VMD aktif: `8086-9A0B` di `PciRoot(0x0)/Pci(0xe,0x0)`, ACPI `\_SB.PC00.VMD0`
- VMD managed: `8086-09AB` di `PciRoot(0x0)/Pci(0x1d,0x0)`

## File hasil kerja

- Repo: `C:\Users\<user>\myproject\external\OpCore-Simplify`
- `Scripts\iasl.exe` — di-download, dibutuhkan tool
- `SysReport\Report.json` — report asli
- `SysReport\Report_original.json` — backup
- `SysReport\Report_no_vmd.json` — report sudah dipatch
- `SysReport\ACPI\` — dump ACPI
- `patch_report.py` — buang entri VMD + Bluetooth, bikin `Report_no_vmd.json`
- `Results\EFI\` — EFI hasil build, target macOS Tahoe 26
- `Results\EFI\OC\Kexts\IntelVMD.kext` — kext VMD dari `github.com/macintelk/IntelVMD`
- `Results\EFI\OC\Kexts\NVMeFix.kext` — NVMeFix 1.1.3
- `patch_efi.py` — patch config EFI
- `Results\EFI\OC\config.before-vmd.plist` — backup config sebelum patch

## Isi patch EFI

- `Kernel → Add`: tambah `IntelVMD.kext` dan `NVMeFix.kext`
- `DeviceProperties`: `name = VMD0` di `PciRoot(0x0)/Pci(0xe,0x0)`
- NVRAM `csr-active-config`: di-OR dengan `0x803` (hasil `0xA03`)
- `SecureBootModel = Disabled`
- `Misc → Boot → Timeout = 0`
- `HideAuxiliary = False`
- `ShowPicker = True`
- ocvalidate 1.0.8: **no issues found**

Catatan: `patch_efi.py` kalau dijalankan ulang restore dulu dari `config.before-vmd.plist`, jadi ga dobel entry.

## Sebelum install

1. Backup data NVMe — isinya masih Windows.
2. Cek BitLocker dari PowerShell Administrator:

```powershell
Get-CimInstance -Namespace root\cimv2\security\MicrosoftVolumeEncryption -ClassName Win32_EncryptableVolume | Select DriveLetter, ProtectionStatus, ConversionStatus
```

- `ProtectionStatus : On` → matiin dulu pakai `Disable-BitLocker -MountPoint C:`
- icon drive di File Explorer ga ada gembok → kemungkinan besar off

3. Matiin hibernasi / fast startup:

```powershell
powercfg /h off
```

4. Bersihin Windows dulu. Kondisi terakhir: C: kepakai ~128 GB dari 237 GB, free ~109 GB. Jangan shrink ke 130 GB — Windows cuma dapet 2 GB free.

## Dual boot — alokasi

Target sementara: Windows ~160 GB, macOS ~76 GB.

Setelah free space Windows cukup:

```powershell
Resize-Partition -DriveLetter C -Size 160GB
New-Partition -DiskNumber 0 -UseMaximumSize -DriveLetter M
Format-Volume -DriveLetter M -FileSystem EXFAT -NewFileSystemLabel macOS
```

Kalau used Windows bisa ditekan ke ~135 GB, alokasi bisa diubah jadi Windows 140 GB / macOS 97 GB.

## Install macOS

1. Bikin USB installer Tahoe pakai UnPlugged.
2. Copy isi `Results\EFI` ke EFI USB, replace yang lama.
3. Reboot, tekan F9 berulang kali, pilih entry USB / OpenCore.
4. Picker harus nahan (Timeout = 0).
5. Pilih `Install macOS Tahoe`.
6. Disk Utility → View → Show All Devices.
7. Pilih **partisi `macOS` yang exFAT**, erase ke APFS, nama `Macintosh HD`.
8. Jangan pilih disk Samsung paling atas — itu erase seluruh disk.
9. Install macOS ke volume itu.

## Habis install

1. Copy cuma folder `OC` ke EFI internal — jangan timpa `\EFI\Microsoft`:

   - dari Windows: `mountvol X: /S`, copy, `mountvol X: /D`
   - dari macOS: `sudo diskutil mount disk0s1`, lalu copy

2. Di config internal, set `Misc → Boot → LauncherOption = Full`, save, reboot.
3. F9 → pilih `Windows Boot Manager` atau `OpenCore`.
4. Entry Windows juga harus muncul di picker karena `ScanPolicy = 0`.

## USB mapping

- `UTBDefault.kext` masih di `Results\EFI\OC\Kexts`
- ganti dengan `UTBMap.kext` hasil USBToolBox
- jalankan OC Snapshot pakai ProperTree, save

## Troubleshooting

### NVMe ga muncul di Disk Utility

```text
kextstat | grep -i vmd
```

Harus keluar `com.intelosx.IntelVMD`. Kalau ga keluar, cek `name = VMD0` di DeviceProperties.

### Kernel panic

- boot-args sudah `-v debug=0x100 keepsyms=1`
- screenshot panic, baris atas biasanya nyebut kext yang bermasalah
- matiin kext dari Windows:

```powershell
mountvol X: /S
python -c "import plistlib; p=r'X:\EFI\OC\config.plist'; d=plistlib.load(open(p,'rb')); [e.__setitem__('Enabled',False) for e in d['Kernel']['Add'] if e.get('BundlePath')=='IntelVMD.kext']; plistlib.dump(d,open(p,'wb'))"
mountvol X: /D
```

- atau restore `config.before-vmd.plist`
- fallback: install ke SSD eksternal lewat USB
- alternatif kext: commit `87ab7610` / `19170a6d` dari repo IntelVMD

### Kext ga ke-load karena AMFI

tambah ke boot-args:

```text
amfi_get_out_of_my_way=1
```

dan naikin `csr-active-config` ke `0xE03`.

### WiFi

`RTL8822CE` masih pakai `rtw88.kext` dari tool. Kalau ga jalan, ganti ke Intel AX200/AX210 M.2 2230.

### Bluetooth

Section Bluetooth sengaja dibuang dari report karena repo `RealtekBluetoothFirmware` balas 404. Dampaknya Bluetooth Realtek ga aktif di macOS. Bisa pakai dongle USB nanti.
