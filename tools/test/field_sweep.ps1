# Wander every encounter map on an autopilot walk (AUTOWALK) so field enemies spot, chase and fight the party.
# usage: powershell -File tools/test/field_sweep.ps1 [-Maps 4,5,6] [-Frames 5400] [-Every 450]
param([int[]]$Maps = @(4,5,6,7,8,10,11,12,13,15,16,17,18,19,20,22,23,24,25,26), [int]$Frames = 5400, [int]$Every = 450, [int]$Quest = 47)
$py = 'C:\Users\david\AppData\Local\Python\pythoncore-3.14-64\python.exe'
foreach ($m in $Maps) {
    (Get-Item src/game/main.c).LastWriteTime = Get-Date
    $out = "out_fs\m$m"
    if (Test-Path $out) { Remove-Item $out -Recurse -Force }
    $b = make rom TARGET=fs BUILD=build_fs EXTRA_CFLAGS="-DAUTOTEST -DAUTOWALK -DDEBUG_WORLD -DDEBUG_NOAUTO -DDEBUG_QUEST=$Quest -DDEBUG_MAP=$m" 2>&1
    $b | Select-String "error" | Out-File "out_fs_build_$m.txt"
    $p = "120:KEY:START;200:KEY:B:4;240:KEY:B:4"
    for ($f = $Every; $f -le $Frames; $f += $Every) { $p += ";$f`:SHOT:s$($f.ToString('D5'))" }
    & $py tools/test/run.py $p --rom fs.gba --out $out --scale 1 *> "out_fs_$m.txt"
    "done map $m : " + (Get-ChildItem $out -Filter s*.png -ErrorAction SilentlyContinue).Count + " shots"
}

