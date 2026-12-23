# Draws every page of a PDF into one PNG with Windows' own PDF reader, to check the real PDF.
# usage: powershell -NoProfile -ExecutionPolicy Bypass -File pdf_overview.ps1 FILE.pdf OUT.png
param([string]$Pdf,[string]$Out)
$Pdf=(Resolve-Path -LiteralPath $Pdf).Path
Add-Type -AssemblyName System.Runtime.WindowsRuntime, System.Drawing
$null=[Windows.Data.Pdf.PdfDocument,Windows.Data.Pdf,ContentType=WindowsRuntime];$null=[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime];$null=[Windows.Storage.Streams.InMemoryRandomAccessStream,Windows.Storage.Streams,ContentType=WindowsRuntime]
$ms=[System.WindowsRuntimeSystemExtensions].GetMethods()|Where-Object{$_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1}
$op=$ms|Where-Object{$_.IsGenericMethod -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'}|Select-Object -First 1
$ac=$ms|Where-Object{-not $_.IsGenericMethod -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncAction'}|Select-Object -First 1
function Wait-Op($o,$t){$k=$op.MakeGenericMethod($t).Invoke($null,@($o));$null=$k.Wait();$k.Result}
$f=Wait-Op ([Windows.Storage.StorageFile]::GetFileFromPathAsync($Pdf)) ([Windows.Storage.StorageFile])
$d=Wait-Op ([Windows.Data.Pdf.PdfDocument]::LoadFromFileAsync($f)) ([Windows.Data.Pdf.PdfDocument])
$w=480;$h=342;$b=New-Object Drawing.Bitmap ($w*4),($h*[int][math]::Ceiling($d.PageCount/4));$g=[Drawing.Graphics]::FromImage($b);$g.Clear([Drawing.Color]::DimGray)
for($i=0;$i -lt $d.PageCount;$i++){$p=$d.GetPage($i);$st=New-Object Windows.Storage.Streams.InMemoryRandomAccessStream
$null=$ac.Invoke($null,@($p.RenderToStreamAsync($st))).Wait();$im=[Drawing.Image]::FromStream([IO.WindowsRuntimeStreamExtensions]::AsStream($st))
$g.DrawImage($im,(New-Object Drawing.Rectangle (($i%4)*$w),([int][math]::Floor($i/4)*$h),470,332))}
$b.Save($Out);"$($d.PageCount) pages -> $Out";exit 0
