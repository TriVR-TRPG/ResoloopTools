#requires -Version 7.7
[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateRange(1,65535)][int]$Port,
    [string]$ResonitePath = $env:RESONITE_MANAGED_DATA_PATH,
    [ValidateNotNullOrEmpty()][string]$Parent = 'Root',
    [ValidateCount(3,3)][double[]]$Position = @(-0.55,0.9,1.5),
    [switch]$Apply
)
$ErrorActionPreference = 'Stop'
$original = @{}
foreach ($key in 'PATH','DOTNET_ROLL_FORWARD','RESONITE_LINK_URL') {
    $original[$key] = [Environment]::GetEnvironmentVariable($key)
}
Push-Location -LiteralPath $PSScriptRoot
try {
    & "$PSScriptRoot/Build.ps1" -RecordOnly -ResonitePath $ResonitePath -Port $Port
    $env:PATH = (Join-Path $PSScriptRoot '.tools/bin') + [IO.Path]::PathSeparator + $env:PATH
    $env:DOTNET_ROLL_FORWARD = 'LatestMajor'
    $env:RESONITE_LINK_URL = "ws://localhost:$Port/"
    $mode = if ($Apply) { 'apply' } else { 'diff' }
    $xyz = ($Position | ForEach-Object { $_.ToString([Globalization.CultureInfo]::InvariantCulture) }) -join ','
    node scripts/deploy.cjs $Parent $xyz $mode
    if ($LASTEXITCODE) { throw 'ResoLoop deployment failed' }
} finally {
    foreach ($key in $original.Keys) { [Environment]::SetEnvironmentVariable($key,$original[$key]) }
    Pop-Location
}
