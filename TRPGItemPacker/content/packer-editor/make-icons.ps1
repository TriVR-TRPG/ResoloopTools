# Original monochrome icons, generated locally for portable texture import.
Add-Type -AssemblyName System.Drawing
$iconDir = Join-Path $PSScriptRoot '../../../shared/images/packer'
New-Item -ItemType Directory -Path $iconDir -Force | Out-Null
foreach ($iconName in @('horizontal','vertical','grid','move')) {
    $bitmap = [System.Drawing.Bitmap]::new(256,256)
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    $graphics.Clear([System.Drawing.Color]::Transparent)
    $graphics.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $pen = [System.Drawing.Pen]::new([System.Drawing.Color]::White,12)
    $pen.StartCap = [System.Drawing.Drawing2D.LineCap]::Round
    $pen.EndCap = [System.Drawing.Drawing2D.LineCap]::Round
    $pen.LineJoin = [System.Drawing.Drawing2D.LineJoin]::Round
    switch ($iconName) {
        'horizontal' { foreach ($x in @(42,108,174)) { $graphics.DrawRectangle($pen,$x,48,40,160) } }
        'vertical' { foreach ($y in @(42,108,174)) { $graphics.DrawRectangle($pen,48,$y,160,40) } }
        'grid' { foreach ($x in @(44,146)) { foreach ($y in @(44,146)) { $graphics.DrawRectangle($pen,$x,$y,66,66) } } }
        'move' {
            $graphics.DrawLine($pen,128,32,128,224); $graphics.DrawLine($pen,32,128,224,128)
            $graphics.DrawLine($pen,128,32,98,64); $graphics.DrawLine($pen,128,32,158,64)
            $graphics.DrawLine($pen,128,224,98,192); $graphics.DrawLine($pen,128,224,158,192)
            $graphics.DrawLine($pen,32,128,64,98); $graphics.DrawLine($pen,32,128,64,158)
            $graphics.DrawLine($pen,224,128,192,98); $graphics.DrawLine($pen,224,128,192,158)
        }
    }
    $bitmap.Save((Join-Path $iconDir ($iconName+'.png')),[System.Drawing.Imaging.ImageFormat]::Png)
    $pen.Dispose(); $graphics.Dispose(); $bitmap.Dispose()
}
