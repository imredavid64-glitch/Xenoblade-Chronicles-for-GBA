# Run a ROM in mGBA, optionally send timed key presses, and grab native-resolution
# (240x160) screenshots with mGBA's own F12 hotkey. Window capture can't be used:
# mGBA's GL surface comes out blank.
#
# usage: powershell -NoProfile -File tools\test\snap.ps1 -Rom xenoblade.gba -OutDir tools\test\out
#          -Plan "3:SHOT:title;4:KEY:ENTER;6:SHOT:after"
#
# Plan entries are "seconds:ACTION:arg" separated by ';' (seconds since launch):
#   SHOT:<name>   screenshot saved as <OutDir>\<name>.png
#   KEY:<name>    tap a key (A B START SELECT UP DOWN LEFT RIGHT L R), held ~80ms
#   HOLD:<name>:<ms>   hold key for a duration
param(
    [string]$Rom = "xenoblade.gba",
    [string]$OutDir = "tools\test\out",
    [string]$Plan = "3:SHOT:shot",
    [string]$Exe = "C:\Program Files\mGBA\mGBA.exe",
    [int]$Tail = 1
)

Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System; using System.Runtime.InteropServices;
public class KB {
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
}
"@

$vk = @{ A=0x58; B=0x5A; START=0x0D; SELECT=0x08; UP=0x26; DOWN=0x28; LEFT=0x25; RIGHT=0x27; L=0x41; R=0x53; F12=0x7B }
function Press($name, $ms) {
    $k = [byte]$vk[$name.ToUpper()]
    [KB]::keybd_event($k, 0, 0, [UIntPtr]::Zero)
    Start-Sleep -Milliseconds $ms
    [KB]::keybd_event($k, 0, 2, [UIntPtr]::Zero)
}

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$OutDir = (Resolve-Path $OutDir).Path
$shots = Join-Path $OutDir "_raw"
Remove-Item -Recurse -Force $shots -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force -Path $shots | Out-Null

$romPath = (Resolve-Path $Rom).Path
$p = Start-Process -FilePath $Exe -ArgumentList @("-C", "screenshotPath=$shots", "`"$romPath`"") -PassThru
$t0 = Get-Date
$steps = $Plan.Split(";") | Where-Object { $_ -ne "" } | ForEach-Object {
    $f = $_.Split(":"); [pscustomobject]@{ T = [double]$f[0]; Act = $f[1].ToUpper(); Arg = $f[2]; Arg2 = $f[3] }
} | Sort-Object T

foreach ($s in $steps) {
    $wait = $s.T - ((Get-Date) - $t0).TotalSeconds
    if ($wait -gt 0) { Start-Sleep -Milliseconds ([int]($wait * 1000)) }
    $p.Refresh()
    if ($p.HasExited) { Write-Host "EMULATOR EXITED early (code $($p.ExitCode))"; exit 1 }
    [KB]::ShowWindow($p.MainWindowHandle, 9) | Out-Null
    [KB]::SetForegroundWindow($p.MainWindowHandle) | Out-Null
    switch ($s.Act) {
        "KEY"  { Press $s.Arg 80 }
        "HOLD" { Press $s.Arg ([int]$s.Arg2) }
        "SHOT" {
            $before = @(Get-ChildItem $shots -Filter *.png -ErrorAction SilentlyContinue).Count
            Press "F12" 60
            for ($i = 0; $i -lt 30; $i++) {
                Start-Sleep -Milliseconds 100
                $now = @(Get-ChildItem $shots -Filter *.png -ErrorAction SilentlyContinue)
                if ($now.Count -gt $before) { break }
            }
            $new = Get-ChildItem $shots -Filter *.png | Sort-Object LastWriteTime | Select-Object -Last 1
            if ($new) { Copy-Item $new.FullName (Join-Path $OutDir "$($s.Arg).png") -Force; Write-Host "saved $($s.Arg).png" }
            else { Write-Host "no screenshot produced for $($s.Arg)" }
        }
    }
}
Start-Sleep -Milliseconds 300
Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
