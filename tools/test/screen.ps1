param([string]$Rom="xenoblade.gba",[string]$Out="tools\test\out\screen.png",[double]$Wait=4)
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$rom=(Resolve-Path $Rom).Path
$p=Start-Process "C:\Program Files\mGBA\mGBA.exe" -ArgumentList @("`"$rom`"") -PassThru
Start-Sleep $Wait
$p.Refresh()
Write-Host "title: $($p.MainWindowTitle)"
$b=[System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$bmp=New-Object System.Drawing.Bitmap $b.Width,$b.Height
$g=[System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($b.Location,[System.Drawing.Point]::Empty,$b.Size)
$bmp.Save((Join-Path (Get-Location) $Out))
Stop-Process $p -Force
