# Package the checked record and assets produced by Record.ps1.
$metadata = [ordered]@{
    id='R-Main'
    ownerId='trpgitempacker'
    assetUri="packdb:///$recordHash"
    version=[ordered]@{globalVersion=0;localVersion=0;lastModifyingUserId=$null;lastModifyingMachineId=$null}
    name=$plan.itemName
    description='TRPGItemPacker'
    recordType='object'
    path=''
    tags=@('TRPG')
    isPublic=$false
    isListed=$false
    isDeleted=$false
    isReadOnly=$false
    thumbnailUri=$null
    assetManifest=$null
}
$utf8 = [Text.UTF8Encoding]::new($false)
[IO.File]::WriteAllText("$folder/R-Main.record",($metadata | ConvertTo-Json -Depth 5),$utf8)
$package = Join-Path $folder 'TRPGItemPacker.resonitepackage'
$temp = "$package.partial"
$handle = [IO.File]::Create($temp)
try {
    $zip = [IO.Compression.ZipArchive]::new($handle,[IO.Compression.ZipArchiveMode]::Create)
    try {
        $entries = [ordered]@{'R-Main.record'="$folder/R-Main.record"}
        foreach ($pair in $assets.GetEnumerator()) { $entries["Assets/$($pair.Key)"]=$pair.Value }
        foreach ($pair in $entries.GetEnumerator()) {
            $entry = $zip.CreateEntry($pair.Key)
            $entry.LastWriteTime = [DateTimeOffset]::new(2000,1,1,0,0,0,[TimeSpan]::Zero)
            $stream = $entry.Open()
            try { $stream.Write([IO.File]::ReadAllBytes($pair.Value)) }
            finally { $stream.Dispose() }
        }
    } finally { $zip.Dispose() }
} finally { $handle.Dispose() }
$zip = [IO.Compression.ZipFile]::OpenRead($temp)
try {
    foreach ($hash in $assets.Keys) {
        $stream = $zip.GetEntry("Assets/$hash").Open()
        try { if ((Get-FileHash -InputStream $stream).Hash -ne $hash) { throw "Invalid asset $hash" } }
        finally { $stream.Dispose() }
    }
} finally { $zip.Dispose() }
[IO.File]::Move($temp,$package,$true)
Write-Host "OK  $package"
