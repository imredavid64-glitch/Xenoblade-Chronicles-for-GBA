# Launch an emulator on a ROM, optionally send keys, screenshot its window, then close it.
# Usage: powershell -File tools\shot.ps1 -Exe <emu.exe> -Rom <rom.gba> -Out <png> [-Wait 3] [-Keys "{ENTER}"] [-KeyDelay 2] [-Wait2 2] [-Out2 <png>]
param(
    [string]$Exe = "C:\Program Files\mGBA\mGBA.exe",
    [string]$Rom = "xenoblade.gba",
    [string]$Out = "shot.png",
    [int]$Wait = 3,
    [string]$Keys = "",
    [int]$Wait2 = 2,
    [string]$Out2 = "",
    [string]$Hold = ""        # key to hold during Wait2 (via repeated SendKeys), e.g. "{RIGHT}"
)

Add-Type -AssemblyName System.Windows.Forms, System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public class Win {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref POINT p);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, int nFlags);
  [StructLayout(LayoutKind.Sequential)] public struct POINT { public int X, Y; }
}
"@

function Snap($path, $p) {
    $h = $p.MainWindowHandle
    if ($h -eq 0) { Write-Host "No window handle"; return }
    [Win]::ShowWindow($h, 9) | Out-Null
    [Win]::SetForegroundWindow($h) | Out-Null
    Start-Sleep -Milliseconds 300
    $c = New-Object Win+RECT
    [Win]::GetClientRect($h, [ref]$c) | Out-Null
    $w = $c.R - $c.L; $ht = $c.B - $c.T
    if ($w -le 0 -or $ht -le 0) { Write-Host "Zero client size"; return }
    $bmp = New-Object System.Drawing.Bitmap $w, $ht
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $hdc = $g.GetHdc()
    [Win]::PrintWindow($h, $hdc, 0) | Out-Null
    $g.ReleaseHdc($hdc)
    $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
    Write-Host "saved $path (${w}x${ht})"
}

$p = Start-Process -FilePath $Exe -ArgumentList "`"$Rom`"" -PassThru
Start-Sleep -Seconds $Wait
$p.Refresh()
if ($p.HasExited) { Write-Host "EMULATOR EXITED early, code $($p.ExitCode)"; exit 1 }
Snap $Out $p
if ($Keys -ne "") {
    [Win]::SetForegroundWindow($p.MainWindowHandle) | Out-Null
    [System.Windows.Forms.SendKeys]::SendWait($Keys)
}
if ($Out2 -ne "") {
    if ($Hold -ne "") {
        $end = (Get-Date).AddSeconds($Wait2)
        while ((Get-Date) -lt $end) { [System.Windows.Forms.SendKeys]::SendWait($Hold); Start-Sleep -Milliseconds 30 }
    } else { Start-Sleep -Seconds $Wait2 }
    $p.Refresh()
    Snap $Out2 $p
}
Stop-Process -Id $p.Id -Force
