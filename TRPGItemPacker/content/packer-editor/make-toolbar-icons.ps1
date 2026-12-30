# Editable vector primitives; one shared stroke system, transparent white masks.
Add-Type -AssemblyName System.Drawing
$outputDir = Join-Path $PSScriptRoot '../../../shared/images/packer'
function Line($x1,$y1,$x2,$y2) { $g.DrawLine($p,[single]$x1,[single]$y1,[single]$x2,[single]$y2) }
function Circle($x,$y,$w,$h) { $g.DrawEllipse($p,[single]$x,[single]$y,[single]$w,[single]$h) }
function Poly($coords) { $points = for($i=0;$i -lt $coords.Count;$i+=2){[System.Drawing.PointF]::new($coords[$i],$coords[$i+1])};$g.DrawLines($p,[System.Drawing.PointF[]]$points) }
foreach($name in @('pipette','camera-off','hand','reset','footsteps','magnet','scale','select','users','globe','shield','check-all','close','chevron-left','round-fill','round-border')) {
 $bmp=[System.Drawing.Bitmap]::new(256,256);$g=[System.Drawing.Graphics]::FromImage($bmp)
 $g.Clear([System.Drawing.Color]::Transparent);$g.SmoothingMode=[System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
 $g.ScaleTransform(10.666667,10.666667)
 $p=[System.Drawing.Pen]::new([System.Drawing.Color]::White,1.6);$p.StartCap='Round';$p.EndCap='Round';$p.LineJoin='Round'
 switch($name){
  'pipette' { $path=[System.Drawing.Drawing2D.GraphicsPath]::new();$path.AddBezier(13,7,16,1,20,1,22,4);$path.AddBezier(22,4,23,7,20,9,18,12);$g.DrawPath($p,$path);$path.Dispose();Line 10 6 19 15;Poly @(12,8,4,16,4,20,8,20,16,12);Line 3 21 2 22 }
  'camera-off' { Poly @(4,8,3,8,3,19,21,19,21,8,16,8,14,5,10,5,8,8);$g.DrawArc($p,8,9,8,8,10,200);Line 3 3 21 21 }
  'hand' { $path=[System.Drawing.Drawing2D.GraphicsPath]::new();$path.AddLines([System.Drawing.PointF[]]@([System.Drawing.PointF]::new(7,12),[System.Drawing.PointF]::new(7,6),[System.Drawing.PointF]::new(10,6),[System.Drawing.PointF]::new(10,12),[System.Drawing.PointF]::new(10,3),[System.Drawing.PointF]::new(13,3),[System.Drawing.PointF]::new(13,12),[System.Drawing.PointF]::new(13,5),[System.Drawing.PointF]::new(16,5),[System.Drawing.PointF]::new(16,12),[System.Drawing.PointF]::new(16,8),[System.Drawing.PointF]::new(19,8),[System.Drawing.PointF]::new(19,15)));$path.AddBezier(19,15,19,23,11,23,8,19);$path.AddLine(8,19,3,13);$path.AddBezier(3,13,2,11,4,10,7,14);$g.DrawPath($p,$path);$path.Dispose() }
  'reset' { $g.DrawArc($p,4,4,16,16,215,305);Poly @(3,4,3,10,9,10) }
  'footsteps' { $g.DrawBezier($p,7,3,2,3,3,12,6,12);$g.DrawBezier($p,6,12,9,12,12,4,7,3);$g.DrawArc($p,5,15,3,2,0,180);Line 5 15 8 15;$g.DrawBezier($p,16,8,11,8,12,17,15,17);$g.DrawBezier($p,15,17,18,17,21,9,16,8);$g.DrawArc($p,14,20,3,2,0,180);Line 14 20 17 20 }
  'magnet' { Poly @(4,5,4,13);$g.DrawArc($p,4,5,16,16,0,180);Line 20 5 20 13;Poly @(9,5,9,13);$g.DrawArc($p,9,10,6,6,0,180);Line 15 5 15 13;Line 4 5 9 5;Line 15 5 20 5;Line 4 9 9 9;Line 15 9 20 9 }
  'scale' { $g.DrawRectangle($p,4,13,7,7);Poly @(4,9,4,4,9,4);Poly @(15,4,20,4,20,9);Poly @(20,15,20,20,15,20);Line 12 12 20 4 }
  'select' { Poly @(3,8,3,3,8,3);Poly @(16,3,21,3,21,8);Poly @(21,16,21,21,16,21);Poly @(8,21,3,21,3,16);$g.DrawRectangle($p,8,8,8,8) }
  'users' { Circle 7 3 7 7;$g.DrawArc($p,3,13,15,12,180,180);$g.DrawArc($p,14,3,7,7,270,175);$g.DrawArc($p,15,13,7,10,270,90) }
  'globe' { Circle 3 3 18 18;Circle 8 3 8 18;Line 3 12 21 12 }
  'shield' { Poly @(12,3,20,6,19,14,16,18,12,21,8,18,5,14,4,6,12,3);Poly @(8,12,11,15,16,9) }
  'check-all' { Poly @(3,7,5,9,9,4);Line 12 7 21 7;Poly @(3,16,5,18,9,13);Line 12 16 21 16 }
  'close' { Line 6 6 18 18;Line 18 6 6 18 }
  'chevron-left' { Poly @(15,5,8,12,15,19) }
  default { $path=[System.Drawing.Drawing2D.GraphicsPath]::new();$path.AddArc(0.8,0.8,10,10,180,90);$path.AddArc(13.2,0.8,10,10,270,90);$path.AddArc(13.2,13.2,10,10,0,90);$path.AddArc(0.8,13.2,10,10,90,90);$path.CloseFigure();if($name -eq 'round-fill'){$g.FillPath([System.Drawing.Brushes]::White,$path)}else{$p.Width=0.65;$g.DrawPath($p,$path)};$path.Dispose() }
 }
 $bmp.Save((Join-Path $outputDir ('ui-'+$name+'.png')),[System.Drawing.Imaging.ImageFormat]::Png)
 $p.Dispose();$g.Dispose();$bmp.Dispose()
}
