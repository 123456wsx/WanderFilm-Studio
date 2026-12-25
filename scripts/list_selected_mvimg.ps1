$manifest = Get-Content "D:\Picture\Shakers\2026-12-川西\Analysis\manifest.json" -Raw | ConvertFrom-Json
$selected_mvimg = $manifest.assets | Where-Object { $_.selected -and $_.filename -like "MVIMG_*" }
$selected_mvimg | ForEach-Object { 
    [PSCustomObject]@{
        id = $_.id
        filename = $_.filename
        kind = $_.kind
        path = $_.path
    } | Format-Table -AutoSize
}