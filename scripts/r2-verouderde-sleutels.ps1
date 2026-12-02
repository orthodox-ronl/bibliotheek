# Wis blad-PDF's op R2 production/ waar de echte site niet meer naar verwijst.
# Droge run:  .\scripts\r2-verouderde-sleutels.ps1      Wissen:  ... --apply

$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

$envPs1 = Join-Path $PSScriptRoot "r2-env.ps1"
$envCmd = Join-Path $PSScriptRoot "r2-env.cmd"
if (Test-Path -LiteralPath $envPs1) {
    . $envPs1
} elseif (Test-Path -LiteralPath $envCmd) {
    cmd.exe /d /c "call `"$envCmd`""
}

python (Join-Path $PSScriptRoot "r2_verouderde_sleutels.py") @args
exit $LASTEXITCODE
