# Opens the report in Word, fills in the Table of Contents, List of Figures and List of Tables,
# saves it and exports a PDF.  Usage:  .\scripts\update_report_fields.ps1 <report.docx> [<report.pdf>]
param([Parameter(Mandatory = $true)][string]$Docx, [string]$Pdf)
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $doc = $word.Documents.Open((Resolve-Path $Docx).Path)
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    $doc.Fields.Update() | Out-Null
    foreach ($toc in $doc.TablesOfContents) { $toc.UpdatePageNumbers() }
    $doc.Save()
    if ($Pdf) { $doc.ExportAsFixedFormat($Pdf, 17) }
    $doc.Close()
    "updated"
} finally {
    $word.Quit()
}
