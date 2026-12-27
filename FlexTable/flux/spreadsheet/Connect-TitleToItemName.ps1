param(
    [Parameter(Mandatory)]
    [string[]]$Item,

    [string]$Url = $env:RESONITE_LINK_URL,

    [string]$ResoLoopExecutable = "resoloop"
)

$ErrorActionPreference = 'Stop'
$resoloop = $ResoLoopExecutable
$copyType = '[FrooxEngine]FrooxEngine.ValueCopy<string>'

function Invoke-ResoLoop([string[]]$Arguments) {
    $options = @('--json')
    if ($Url) { $options += @('--url', $Url) }
    $response = & $resoloop @Arguments @options | ConvertFrom-Json
    if (!$response.ok) {
        throw "$($response.error.code) $($response.error.message)"
    }
    $response.data
}

function Get-ChildSlot($slot, [string]$name) {
    $matches = @($slot.children | Where-Object name -ceq $name)
    if ($matches.Count -ne 1) {
        throw "Expected one '$name' Slot below '$($slot.name)'."
    }
    $matches[0]
}

function Get-TitleDrive($title, $root, $text) {
    $drives = @($title.components | Where-Object {
        $_.type -eq $copyType -and $_.members.Target.targetId -eq $root.members.Name.id
    })
    if ($drives.Count -gt 1 -or ($drives.Count -eq 1 -and (
        $drives[0].members.Source.targetId -ne $text.members.Content.id -or
        $drives[0].members.WriteBack.value -or !$drives[0].members.Enabled.value
    ))) {
        throw "The Name of item '$($root.id)' already has a different title drive."
    }
    $drives
}

foreach ($selector in $Item) {
    $root = Invoke-ResoLoop @('inspect', $selector, '--depth', '1', '--members')
    if (!$root.members.Name.id -or $root.components.type -notcontains '[FrooxEngine]FrooxEngine.ObjectRoot') {
        throw "'$selector' is not an item Root Slot."
    }

    $canvas = Get-ChildSlot $root 'Canvas'
    $canvas = Invoke-ResoLoop @('inspect', $canvas.id, '--depth', '3')
    $panel = Get-ChildSlot $canvas 'Panel'
    $toolbar = Get-ChildSlot $panel 'Toolbar'
    $title = Get-ChildSlot $toolbar 'Title'
    $title = Invoke-ResoLoop @('inspect', $title.id, '--depth', '2', '--members')
    $inputFace = Get-ChildSlot $title 'Input'
    $textSlot = Get-ChildSlot $inputFace 'Text'
    $labels = @($textSlot.components | Where-Object type -eq '[FrooxEngine]FrooxEngine.UIX.Text')
    if ($labels.Count -ne 1 -or !$labels[0].members.Content.id) {
        throw "Could not identify the title field on item '$($root.id)'."
    }
    $label = $labels[0]

    $drive = Get-TitleDrive $title $root $label
    $added = !$drive
    if ($added) {
        $null = Invoke-ResoLoop @(
            'component', 'add', $title.id, $copyType,
            '--set', "Source=$($label.members.Content.id)",
            '--set', 'WriteBack=false',
            '--set', "Target=$($root.members.Name.id)"
        )
    }

    # Binding can change the item name immediately. Verify by the same Slot ID.
    $updatedRoot = Invoke-ResoLoop @('inspect', $root.id, '--depth', '0', '--members')
    $updatedTitle = Invoke-ResoLoop @('inspect', $title.id, '--depth', '0', '--members')
    $updatedLabel = Invoke-ResoLoop @('component', 'inspect', $label.id)
    $confirmedDrive = Get-TitleDrive $updatedTitle $updatedRoot $updatedLabel
    if (!$confirmedDrive -or $updatedRoot.name -cne $updatedLabel.members.Content.value) {
        throw "Could not verify the title drive on item '$($root.id)'."
    }
    [pscustomobject]@{ ItemId = $root.id; Name = $updatedRoot.name; DriveId = $confirmedDrive.id; Added = $added }
}
