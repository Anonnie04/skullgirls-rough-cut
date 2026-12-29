# Create the human-testing entry point without launching or rebuilding the game.
param(
    [string]$ProjectDirectory = (Join-Path $PSScriptRoot '..'),
    [string]$ShortcutDirectory = [Environment]::GetFolderPath('Desktop')
)
$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path -LiteralPath $ProjectDirectory).ProviderPath
$runtimeRoot = Join-Path $projectRoot 'runtime'
$executable = Join-Path $runtimeRoot 'skullgirls-main-menu.exe'
if (-not (Test-Path -LiteralPath $executable -PathType Leaf)) {
    throw "No staged human-testing build: $executable"
}
$desktopRoot = (Resolve-Path -LiteralPath $ShortcutDirectory).ProviderPath
$shortcutPath = Join-Path $desktopRoot 'Skullgirls - Play Latest.lnk'
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($shortcutPath)
# Preserve an existing unrelated shortcut before replacing it.
if ((Test-Path -LiteralPath $shortcutPath) -and $shortcut.TargetPath -ne $executable) {
    $backup = "$shortcutPath.$([DateTime]::UtcNow.ToString('yyyyMMddHHmmssfff')).bak"
    Copy-Item -LiteralPath $shortcutPath -Destination $backup
}
$shortcut.TargetPath = $executable
$shortcut.WorkingDirectory = $runtimeRoot
$shortcut.Arguments = ''
$shortcut.IconLocation = "$executable,0"
$shortcut.Description = 'Play the latest verified local testing build of Skullgirls: Rough Cut.'
$shortcut.WindowStyle = 1
$shortcut.Save()
$saved = $shell.CreateShortcut($shortcutPath)
if ($saved.TargetPath -ne $executable -or $saved.WorkingDirectory -ne $runtimeRoot) {
    throw 'Shortcut verification failed.'
}
Write-Host "Created: $shortcutPath"
Write-Host "Launches: $($saved.TargetPath)"
Write-Host "Working directory: $($saved.WorkingDirectory)"
