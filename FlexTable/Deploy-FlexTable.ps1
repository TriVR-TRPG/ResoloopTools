#Requires -Version 7.0
param(
    [ValidateRange(1, 65535)]
    [int]$Port,

    [Parameter(Mandatory)]
    [string]$ResonitePath,

    [ValidateNotNullOrEmpty()]
    [string]$Name = '素材リスト',

    [string]$Python = 'py',

    [switch]$Apply,

    [switch]$BuildOnly
)

$ErrorActionPreference = 'Stop'
$previousPath = $env:PATH
$previousUrl = $env:RESONITE_LINK_URL
$previousManagedData = $env:RESONITE_MANAGED_DATA_PATH
$previousFlux = $env:RESOLOOP_FLUX_EXECUTABLE
$previousRollForward = $env:DOTNET_ROLL_FORWARD

if ($BuildOnly -and $Apply) { throw 'Choose either -BuildOnly or -Apply.' }
if (!$BuildOnly -and !$Port) { throw 'Specify -Port for ResoniteLink.' }

function Invoke-ResoLoop([string[]]$Command, [switch]$AllowMissingSlot) {
    # ResoLoop sends structured errors to stderr, including missing checkpoint targets.
    $lines = & $resoloop @Command --json 2>&1 | ForEach-Object { "$_" }
    $answer = $lines | Where-Object { $_ -like '{"ok":*' } | Select-Object -Last 1
    if (!$answer) { throw "No JSON result from resoloop $($Command[0])." }
    $result = $answer | ConvertFrom-Json
    if (!$result.ok) {
        if ($AllowMissingSlot -and $result.error.code -in 'SLOT_NOT_FOUND', 'SLOT_PATH_NOT_FOUND') {
            return $null
        }
        $details = $result.error.context.stderr
        if ($details) { throw "$($result.error.code) $($result.error.message)`n$details" }
        throw "$($result.error.code) $($result.error.message)"
    }
    $result.data
}

function Initialize-Header($AxisItem) {
    # Previously created rows and columns don't inherit new template bindings.
    $heading = $AxisItem.children | Where-Object name -ceq 'Heading'
    $header = $heading.children | Where-Object name -ceq 'Header'
    if ($header.components | Where-Object type -eq '[FrooxEngine]FrooxEngine.UIX.TextField') {
        Repair-TextInput $header
    }
    $binding = @($AxisItem.components | Where-Object { $_.members.VariableName.value -ceq 'Table/HeaderPlaceholder' })
    if ($binding.Count) { return }
    $text = @(($header.children | Where-Object name -ceq 'Text').components |
        Where-Object type -eq '[FrooxEngine]FrooxEngine.UIX.Text')
    if ($text.Count -ne 1 -or !$text.members.NullContent.id) {
        throw "Could not find the header text for '$($AxisItem.id)'."
    }
    $null = Invoke-ResoLoop @('component', 'add', $AxisItem.id, '[FrooxEngine]FrooxEngine.DynamicField<string>',
        '--set', 'VariableName=Table/HeaderPlaceholder', '--set', "TargetField=$($text.members.NullContent.id)",
        '--set', 'OverrideOnLink=false')
}

function Repair-TextInput($Tile, [switch]$Cell) {
    $face = if ($Cell) { @($Tile.children | Where-Object name -ceq 'Input') } else { $Tile }
    $field = @($face.components | Where-Object type -eq '[FrooxEngine]FrooxEngine.UIX.TextField')
    $editors = @($face.components | Where-Object type -eq '[FrooxEngine]FrooxEngine.TextEditor')
    $label = @(($face.children | Where-Object name -ceq 'Text').components |
        Where-Object type -eq '[FrooxEngine]FrooxEngine.UIX.Text')
    $active = @($editors | Where-Object id -eq $field.members.Editor.targetId)
    if (@($face).Count -ne 1 -or $field.Count -ne 1 -or $label.Count -ne 1 -or
        $active.Count -ne 1 -or $active.members.Text.targetId -ne $label.id) {
        throw "Could not verify the input and editor for '$($Tile.id)'."
    }
    # UIX.TextField.OnAttach adds an editor before the manifest binds our own.
    # Keep the editor bound to the native field on each header and cell.
    if ($editors.Count -eq 2) {
        $extra = $editors | Where-Object id -ne $active.id
        $links = $extra.members.PSObject.Properties | Where-Object { $_.Value.targetId }
        if (!$links -and !$extra.members.Text.targetId) {
            $null = Invoke-ResoLoop @('component', 'remove', $extra.id, '--yes')
        }
    }
    if (!$Cell) { return }
    if ($active.members.FinishHandling.value -ne 'NullOnEmpty') {
        $null = Invoke-ResoLoop @('component', 'set', $active.id, 'FinishHandling', 'NullOnEmpty')
    }
    # Old instances have a second Grab source that bypasses TextField's null check.
    $proxy = @($face.components | Where-Object {
        $_.type -eq '[FrooxEngine]FrooxEngine.ValueFieldProxySource<string>' -and
        $_.members.Field.targetId -eq $label.members.Content.id
    })
    if ($proxy.Count -eq 1) {
        $binding = @($Tile.components | Where-Object {
            $_.type -eq '[FrooxEngine]FrooxEngine.DynamicField<bool>' -and
            $_.members.VariableName.value -ceq 'Table/ProxyEnabled' -and
            $_.members.TargetField.targetId -eq $proxy.members.Enabled.id
        })
        if ($binding.Count -eq 1) {
            $null = Invoke-ResoLoop @('component', 'remove', $binding.id, '--yes')
            $null = Invoke-ResoLoop @('component', 'remove', $proxy.id, '--yes')
        }
    }
}

Push-Location -LiteralPath $PSScriptRoot
try {
    $env:PATH = (Join-Path $PSScriptRoot '.tools/bin') + [IO.Path]::PathSeparator + $previousPath
    # Flux-SDK targets .NET 10. Use the newer runtime when loading current Resonite assemblies.
    $env:DOTNET_ROLL_FORWARD = 'LatestMajor'
    if (!$BuildOnly) { $env:RESONITE_LINK_URL = "ws://localhost:$Port/" }
    $env:RESONITE_MANAGED_DATA_PATH = (Resolve-Path -LiteralPath $ResonitePath).Path
    $env:RESOLOOP_FLUX_EXECUTABLE = (Get-Command flux-sdk -CommandType Application | Select-Object -First 1).Source
    $resoloop = (Get-Command resoloop -CommandType Application | Select-Object -First 1).Source

    $pythonArgs = @()
    if ($Python -eq 'py') { $pythonArgs += '-3' }
    & $Python @pythonArgs 'flux/spreadsheet/build_content.py'
    if ($LASTEXITCODE -ne 0) { throw 'UI generation failed.' }

    $modules = @('flux/spreadsheet/cell-modules.json', 'flux/spreadsheet/column-modules.json',
                 'flux/spreadsheet/row-modules.json', 'flux/spreadsheet/modules.json')
    $validatedUi = Invoke-ResoLoop @('validate', 'content/spreadsheet.json', '--brief')
    if (!$validatedUi.valid) { throw 'The generated UI definition is invalid.' }
    $validatedModules = foreach ($module in $modules) {
        $validated = Invoke-ResoLoop @('flux', 'validate-manifest', $module)
        if (!$validated.valid) { throw "The module manifest $module is invalid." }
        $validated
    }
    if ($BuildOnly) {
        $build = New-Item -ItemType Directory -Path 'build' -Force
        $built = [Collections.Generic.HashSet[string]]::new()
        foreach ($module in $validatedModules) {
            foreach ($entry in $module.modules) {
                # Both axis templates use the same HandleInput source.
                if (!$built.Add($entry.source)) { continue }
                $output = Join-Path $build.FullName ($entry.name + '.brson')
                $null = Invoke-ResoLoop @('flux', 'build', $entry.source, '--project', $module.projectDirectory, '--out', $output)
                Write-Output "Built $($entry.name) -> build/$($entry.name).brson"
            }
        }
        return
    }

    # Stage a private manifest so the developer's name does not enter the source definition.
    $document = Get-Content 'content/spreadsheet.json' -Raw -Encoding utf8 | ConvertFrom-Json -AsHashtable
    $document.slot.name = $Name
    $canvas = $document.children | Where-Object { $_.slot.key -eq 'canvas' }
    $panel = $canvas.children | Where-Object { $_.slot.key -eq 'panel' }
    $toolbar = $panel.children | Where-Object { $_.slot.key -eq 'toolbar' }
    $title = $toolbar.children | Where-Object { $_.slot.key -eq 'title' }
    $titleLabel = $title.children[0].children[0].components | Where-Object key -eq 'title-label-text'
    if (!$titleLabel) { throw 'Missing title label in the generated definition.' }
    $titleLabel.initialFields.Content = $Name
    $workDir = Join-Path (Split-Path -Parent $PSScriptRoot) '.work/FlexTable'
    $null = New-Item -ItemType Directory -Path $workDir -Force
    # ResoLoop resolves texture paths relative to the deployment manifest.
    Copy-Item -LiteralPath 'content/spreadsheet-assets' -Destination $workDir -Recurse -Force
    $manifest = Join-Path $workDir '.spreadsheet-deploy.json'
    $document | ConvertTo-Json -Depth 64 | Set-Content -LiteralPath $manifest -Encoding utf8NoBOM

    $state = '.resoloop/state/spreadsheet.json'

    $doctor = Invoke-ResoLoop @('doctor')
    $doctor.checks | Select-Object name, status, message | Format-Table -Wrap
    if (!$doctor.ready) { throw 'ResoniteLink is not ready.' }

    $strict = Invoke-ResoLoop @('validate', $manifest, '--strict', '--brief')
    if (!$strict.valid) { throw 'The deployment definition did not pass connected validation.' }

    $existing = $null
    if (Test-Path -LiteralPath $state) {
        $saved = Get-Content -LiteralPath $state -Raw | ConvertFrom-Json
        if ($saved.slots.item) {
            $existing = Invoke-ResoLoop @('inspect', '$slot:item', '--state', $state, '--depth', '0') -AllowMissingSlot
            if ($existing -and $existing.name -cne $Name) { throw 'The item in the checkpoint has a different name.' }
        }
    }
    if (!$existing) {
        $sameName = @(Invoke-ResoLoop @('find', '--name', $Name, '--exact'))
        if ($sameName.Count) { throw "Found '$Name' outside the deployment checkpoint. Check the target before creating a duplicate." }
        Write-Host "No existing '$Name' found. Planning a new table."
    }
    $plan = Invoke-ResoLoop @('diff', $manifest, '--state', $state, '--brief')
    $plan.operations | Select-Object action, kind, path | Format-Table -Wrap
    $plan | Select-Object creates, updates, renames, deletes | Format-Table
    if (!$plan.valid) { throw 'The deployment plan is invalid.' }
    if (!$Apply) { return }

    $applyArgs = @('apply', $manifest, '--state', $state, '--brief')
    $removals = @($plan.operations | Where-Object action -eq 'delete')
    $obsolete = @(
        "component Root/$Name/Templates/Cell/@cell-template-binding-proxyenabled",
        "component Root/$Name/Templates/Cell/Input/@cell-template-input-face-proxy",
        "slot Root/$Name/State/Selected header",
        "slot Root/$Name/Canvas/Settings footer/Text",
        "slot Root/$Name/Canvas/Settings footer/Edit label"
    )
    if ($plan.deletes -gt 0 -and $removals.Count -eq $plan.deletes -and !($removals | Where-Object {
        "$($_.kind) $($_.path)" -cnotin $obsolete
    })) {
        $applyArgs += '--prune', '--yes'
    }
    $null = Invoke-ResoLoop $applyArgs
    $repeat = Invoke-ResoLoop @('apply', $manifest, '--state', $state, '--brief')
    if ($repeat.slotsCreated -or $repeat.slotsUpdated -or $repeat.componentsAdded -or $repeat.componentsUpdated) {
        throw 'The content did not stabilize after apply.'
    }

    foreach ($key in 'column-template-header', 'row-template-header') {
        $header = Invoke-ResoLoop @('inspect', ('$slot:' + $key), '--state', $state, '--depth', '1', '--members')
        Repair-TextInput $header
    }
    $template = Invoke-ResoLoop @('inspect', '$slot:cell-template', '--state', $state, '--depth', '2', '--members')
    Repair-TextInput $template -Cell
    # Columns/Column/Heading/Header/Text is four levels below Columns.
    $columns = Invoke-ResoLoop @('inspect', '$slot:columns', '--state', $state, '--depth', '4', '--members')
    foreach ($column in $columns.children) { Initialize-Header $column }
    $rows = Invoke-ResoLoop @('inspect', '$slot:rows', '--state', $state, '--depth', '5', '--members')
    foreach ($row in $rows.children) {
        Initialize-Header $row
        foreach ($cell in ($row.children | Where-Object name -ceq 'Cells').children) {
            Repair-TextInput $cell -Cell
        }
    }

    # Install the input events before Table clones the templates.
    foreach ($module in $modules) {
        $deployed = Invoke-ResoLoop @('flux', 'deploy-manifest', $module, '--state', $state)
        $deployed.modules | Select-Object name, action | Format-Table
    }
    $item = Invoke-ResoLoop @('inspect', '$slot:item', '--state', $state, '--depth', '0')
    & './flux/spreadsheet/Connect-TitleToItemName.ps1' -Item $item.id -Url $env:RESONITE_LINK_URL -ResoLoopExecutable $resoloop
} finally {
    $env:PATH = $previousPath
    $env:RESONITE_LINK_URL = $previousUrl
    $env:RESONITE_MANAGED_DATA_PATH = $previousManagedData
    $env:RESOLOOP_FLUX_EXECUTABLE = $previousFlux
    $env:DOTNET_ROLL_FORWARD = $previousRollForward
    Pop-Location
}

