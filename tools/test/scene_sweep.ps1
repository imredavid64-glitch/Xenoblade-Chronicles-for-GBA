# Plays each trigger-scene quest in a DEBUG_WORLD build with battle autopilot; logs + screenshot sheets per quest.
# usage: powershell -File tools/test/scene_sweep.ps1 Q_M02_OUTLOOK Q_M04_TEPHRA ...
param([string[]]$Quests, [int]$Frames = 3600, [int]$Every = 225, [string]$Base = "", [string]$Extra = "")
$py = 'C:\Users\david\AppData\Local\Python\bin\python.exe'
foreach ($q in $Quests) {
    (Get-Item src/game/main.c).LastWriteTime = Get-Date
    $out = "out_sw\$q"
    if (Test-Path $out) { Remove-Item $out -Recurse -Force }
    make rom TARGET=sw BUILD=build_sw EXTRA_CFLAGS="-DAUTOTEST -DDEBUG_WORLD -DDEBUG_QUEST=$(if ($Base) { $Base } else { $q }) $(if ($Extra) { $Extra -replace '@Q', $q })" 2>&1 | Select-String "error" | Out-File "out_sw_build_$q.txt"
    $p = "210:KEY:A:4;270:KEY:A:4;320:KEY:B:4;340:KEY:B:4"
    for ($f = 300; $f -lt $Frames; $f += 24) { $p += ";$f`:KEY:A:4;$($f+12)`:KEY:B:4" }
    for ($f = $Every; $f -lt $Frames; $f += $Every) { $p += ";$f`:SHOT:q$f" }
    for ($try = 0; $try -lt 3; $try++) {
        wsl --shutdown; Start-Sleep 8
        & $py tools/test/run.py $p --rom sw.gba --out $out *> "out_sw_$q.txt"
        if ((Get-ChildItem $out -Filter q*.png -ErrorAction SilentlyContinue).Count -gt 5) { break }
    }
    Push-Location $out; Get-ChildItem q*.png | ForEach-Object { Rename-Item $_ ("s" + $_.Name) }; Pop-Location
    & $py tools/test/sheet.py $out | Out-Null
    "done $q"
}


