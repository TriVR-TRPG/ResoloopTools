# Called by Build.ps1 from the checkout root. Never connects to a world.
$ErrorActionPreference = 'Stop'
$root = (Get-Location).Path
$folder = Join-Path $root 'build'
$native = Join-Path $root 'base/TRPGItemPacker-V2.1.brson'
if ((Get-FileHash -LiteralPath $native).Hash -ne '33a77817addec0e918d6a762ea91cac593532433eaf8320b421f4478fd8f01a9') {
    throw 'V2.1の基準ファイルが一致しません。base/ とGitの差分を確認してください。'
}
$dll = Join-Path $env:RESONITE_MANAGED_DATA_PATH 'Elements.Core.dll'
if (!('PackerRecord' -as [type])) {
    Add-Type -Path $dll
    $refs = (Get-ChildItem "$PSHOME/ref/*.dll").FullName + $dll
    Add-Type -Path "$PSScriptRoot/Pack.cs" -ReferencedAssemblies $refs
}
$plan = Get-Content -LiteralPath "$folder/plan.json" -Raw | ConvertFrom-Json
$record = [PackerRecord]::new($native,$plan.templateName)
$record.SetVersion($plan.version,$plan.itemName)
$logo = $plan.logo
$record.AddLogo($logo.url,$logo.image.PreserveAspect,$logo.image.FlipHorizontally,$logo.image.InteractionTarget)
foreach ($key in 'OffsetMin','OffsetMax','AnchorMin','AnchorMax') {
    $record.Rect(@('操作パネル','Backdrop','Rear cover','trivrLogo'),$key,$logo.rect.$key)
}
foreach ($module in $plan.production) {
    $record.Module("$folder/$($module.name).brson",$module.name,$module.modified)
    if ($module.modified) { Write-Host "Rebuilt graph  $($module.name)" }
}
$source = Join-Path $root 'content/packer-editor'
$color = Get-Content "$source/color-layout.json" -Raw | ConvertFrom-Json
$side = Get-Content "$source/subpanel-layout.json" -Raw | ConvertFrom-Json
$record.SetLayout('Color panel layout','Requested size',$color.size)
$record.SetLayout('Color panel layout','Minimum heights',$color.minimumHeightRules)
$record.SetLayout('Subpanel layout','Public panel width',@($side.publicWidth))
$record.SetLayout('Subpanel layout','Edit panel size',$side.editSize)
$record.SetHelp($plan.help,$color.helpFontSize,$color.helpLineHeight)
$record.ColorRows($color.padding,$color.gap,$color.colorButtonHeight,$color.actionRowHeight)
foreach ($row in $plan.rects) {
    foreach ($key in 'OffsetMin','OffsetMax','AnchorMin','AnchorMax') {
        if ($row.rect.$key) { $record.Rect($row.location,$key,$row.rect.$key) }
    }
}
$assets = [ordered]@{}
foreach ($image in $plan.images) {
    $file = Get-Item -LiteralPath $image.file
    $hash = (Get-FileHash -LiteralPath $file.FullName).Hash.ToLowerInvariant()
    $record.Icon($image.group,$image.name,$hash)
    $assets[$hash] = $file.FullName
}
$main = Join-Path $folder 'TRPGItemPacker.brson'
$record.Save($main)
$recordHash = (Get-FileHash -LiteralPath $main).Hash.ToLowerInvariant()
$assets[$recordHash] = $main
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
flux-sdk parse-record $main --out "$folder/tree.json" | Out-Null
if ($LASTEXITCODE) { throw 'Cannot decode generated record' }
node scripts/verify.cjs
if ($LASTEXITCODE) { throw 'Record checks failed' }
[IO.File]::Move($temp,$package,$true)
Write-Host "OK  $package"
