#requires -Version 7.7
param(
    [string]$ResonitePath = $env:RESONITE_MANAGED_DATA_PATH,
    [switch]$Fixture,
    [switch]$RecordOnly,
    [switch]$ValidateOnly,
    [ValidateRange(0,65535)][int]$Port = 0
)
$ErrorActionPreference = 'Stop'
$original = @{}
foreach ($key in 'PATH','DOTNET_ROLL_FORWARD','RESONITE_MANAGED_DATA_PATH','RESONITE_LINK_URL') {
    $original[$key] = [Environment]::GetEnvironmentVariable($key)
}
Push-Location -LiteralPath $PSScriptRoot
try {
    $env:PATH = (Join-Path $PSScriptRoot '.tools/bin') + [IO.Path]::PathSeparator + $env:PATH
    $env:DOTNET_ROLL_FORWARD = 'LatestMajor'
    if (!$ResonitePath) { $ResonitePath = "${env:ProgramFiles(x86)}\Steam\steamapps\common\Resonite" }
    if (!$ValidateOnly) {
        if (!(Test-Path -LiteralPath (Join-Path $ResonitePath 'FrooxEngine.dll'))) {
            throw 'FrooxEngine.dll のある Resonite フォルダーを -ResonitePath で指定してください。'
        }
        $env:RESONITE_MANAGED_DATA_PATH = (Resolve-Path -LiteralPath $ResonitePath).Path
    }
    if ($Port) { $env:RESONITE_LINK_URL = "ws://localhost:$Port/" }
    $options = @()
    if ($Fixture) { $options += '--fixture' }
    if ($ValidateOnly) { $options += '--validate-only' }
    if ($Port) { $options += '--strict' }
    node scripts/build.cjs @options
    if ($LASTEXITCODE) { throw 'Build failed' }
    if (!$ValidateOnly) {
        . "$PSScriptRoot/scripts/Record.ps1"
        if (!$RecordOnly) { & "$PSScriptRoot/scripts/Package.ps1" }
    }
} finally {
    foreach ($key in $original.Keys) { [Environment]::SetEnvironmentVariable($key,$original[$key]) }
    Pop-Location
}
