# Boot QNX QSTI under Windows QEMU (user-mode networking).
# Requires: winget QEMU + unpacked image under %USERPROFILE%\qnx800\images\qemu\qemu
$ErrorActionPreference = "Stop"
$Qemu = "C:\Program Files\qemu\qemu-system-x86_64.exe"
$ImgRoot = Join-Path $env:USERPROFILE "qnx800\images\qemu\qemu"
$Out = Join-Path $ImgRoot "output"
$Log = Join-Path $PSScriptRoot "..\docs\native-test-results\native-engine.log"

if (-not (Test-Path $Qemu)) { throw "qemu-system-x86_64.exe missing — install SoftwareFreedomConservancy.QEMU" }
if (-not (Test-Path (Join-Path $Out "ifs.bin"))) { throw "ifs.bin missing — finish unpack_qemu_image.sh first" }
if (-not (Test-Path (Join-Path $Out "disk-qemu.vmdk"))) { throw "disk-qemu.vmdk missing" }

$args = @(
  "-pidfile", (Join-Path $Out "qemu.pid"),
  "-nographic",
  "-serial", "mon:stdio",
  "-m", "4G",
  "-smp", "4",
  "-cpu", "max",
  "-kernel", (Join-Path $Out "ifs.bin"),
  "-drive", "file=$(Join-Path $Out 'disk-qemu.vmdk'),if=ide,id=drv0",
  "-netdev", "user,id=net0,hostfwd=tcp::2222-:22,hostfwd=tcp::9080-:8080",
  "-device", "virtio-net-pci,netdev=net0,mac=52:54:00:cf:bf:ed",
  "-object", "rng-random,filename=/dev/urandom,id=rng0",
  "-device", "virtio-rng-pci,rng=rng0"
)

Write-Host "Starting QNX QEMU (SSH hostfwd :2222). Log -> $Log"
& $Qemu @args 2>&1 | Tee-Object -FilePath $Log
