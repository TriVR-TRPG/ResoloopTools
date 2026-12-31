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
$plan = Get-Content -LiteralPath "$folder/plan.json" -Raw | ConvertFrom-Json -DateKind String
$record = [PackerRecord]::new($native,$plan.templateName)
$record.SetVersion($plan.version,$plan.itemName,$plan.publishedAt)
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
$record.SetHelp($plan.help,$color.helpLineHeight)
$record.RoundSprites($plan.roundSize)
foreach ($canvas in $plan.canvases) {
    $record.Canvas($canvas.name,$canvas.scale,$canvas.size,$canvas.position)
}
$record.NormalizeNativeCanvases($color.nativePosition)
$record.ColorRows($color.padding,$color.gap,$color.colorButtonHeight,$color.actionRowHeight)
foreach ($row in $plan.rows) {
    $layout = $row.layout
    if ($row.layoutType -eq 'GridLayout') {
        $record.GridGroup($row.location,$layout.CellSize,$layout.Spacing,$layout.ExpandWidthToFit,$layout.PreserveAspectOnExpand)
    } elseif ($layout) {
        $record.LayoutGroup($row.location,($row.layoutType -eq 'VerticalLayout'),$layout.Spacing,$layout.PaddingLeft,$layout.PaddingTop,$layout.PaddingBottom)
    }
    if ($row.layoutChild -or $row.location[-1].StartsWith('Link to ')) {
        $record.PlaceControl($row.location,$row.index)
    }
    if ($row.metrics) {
        $m = $row.metrics
        $record.Metrics($row.location,$m.MinWidth,$m.PreferredWidth,$m.FlexibleWidth,$m.MinHeight,$m.PreferredHeight)
    }
    if ($row.textSize) { $record.TextSize($row.location,$row.textSize) }
    foreach ($key in 'OffsetMin','OffsetMax','AnchorMin','AnchorMax') {
        if ($row.rect.$key) { $record.Rect($row.location,$key,$row.rect.$key) }
    }
}
$record.BindAudience()
$style = $plan.buttonStyle
$record.StyleButtons($style.TintColorMode,$style.NormalColor,$style.HighlightColor,$style.PressColor,$style.DisabledColor)
$record.Icon('Sidebar icons','hand',$plan.grabIcon)
$assets = [ordered]@{}
foreach ($image in $plan.images) {
    $file = Get-Item -LiteralPath $image.file
    $hash = (Get-FileHash -LiteralPath $file.FullName).Hash.ToLowerInvariant()
    $record.Icon($image.group,$image.name,"packdb:///$hash")
    $assets[$hash] = $file.FullName
}
$main = Join-Path $folder 'TRPGItemPacker.brson'
$record.Save($main)
$recordHash = (Get-FileHash -LiteralPath $main).Hash.ToLowerInvariant()
$assets[$recordHash] = $main
flux-sdk parse-record $main --out "$folder/tree.json" | Out-Null
if ($LASTEXITCODE) { throw 'Cannot decode generated record' }
node scripts/verify.cjs
if ($LASTEXITCODE) { throw 'Record checks failed' }
