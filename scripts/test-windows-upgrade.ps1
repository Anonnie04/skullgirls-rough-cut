param(
    [Parameter(Mandatory=$true)][string]$PreviousInstaller,
    [Parameter(Mandatory=$true)][string]$CurrentInstaller,
    [Parameter(Mandatory=$true)][string]$CurrentChecklist,
    [Parameter(Mandatory=$true)][string]$Data01,
    [Parameter(Mandatory=$true)][string]$Data02,
    [Parameter(Mandatory=$true)][string]$OutputDirectory
)
$ErrorActionPreference = 'Stop'
foreach ($name in @('PreviousInstaller','CurrentInstaller','CurrentChecklist','Data01','Data02')) {
    Set-Variable -Name $name -Value (Resolve-Path -LiteralPath (Get-Variable -Name $name -ValueOnly)).Path
}
$root = [IO.Path]::GetFullPath($OutputDirectory)
if (Test-Path -LiteralPath $root) { throw 'Use a fresh output directory for the upgrade check' }
$destination = [IO.Path]::GetFullPath((Join-Path $root 'Installed Rough Cut'))
if (-not $destination.StartsWith($root + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Unexpected installation target'
}
foreach ($depot in @($Data01,$Data02)) {
    $originalRoot = [IO.Path]::GetFullPath((Split-Path -Parent $depot)) + [IO.Path]::DirectorySeparatorChar
    if (($root + [IO.Path]::DirectorySeparatorChar).StartsWith($originalRoot, [StringComparison]::OrdinalIgnoreCase)) {
        throw 'Test output must be outside the original game directory'
    }
}
$registrySuffix = 'Microsoft\Windows\CurrentVersion\Uninstall\{3EB84B69-2035-42FB-AD01-A47A83C114D9}_is1'
foreach ($prefix in @('HKCU:\Software\','HKCU:\Software\WOW6432Node\','HKLM:\Software\','HKLM:\Software\WOW6432Node\')) {
    if (Test-Path -LiteralPath ($prefix + $registrySuffix)) { throw 'An existing Rough Cut installation must remain untouched' }
}
$archives = @('core.gfs','ui.gfs','ui-win.gfs','sprites.gfs','characters-foits.gfs','characters-art.gfs','stages.gfs','stages-textures.gfs','stages-textures2d.gfs')
$before = @{}
foreach ($depot in @($Data01,$Data02)) {
    foreach ($name in $archives) {
        $file = Get-Item -LiteralPath (Join-Path $depot $name)
        $before[$file.FullName] = @($file.Length,$file.LastWriteTimeUtc.Ticks)
    }
}
New-Item -ItemType Directory -Path $root | Out-Null
$receipt = @{
    status = 'running'
    previous_installer_sha256 = (Get-FileHash -LiteralPath $PreviousInstaller).Hash.ToLowerInvariant()
    current_installer_sha256 = (Get-FileHash -LiteralPath $CurrentInstaller).Hash.ToLowerInvariant()
    scope = 'Windows silent upgrade, remembered data paths, preserved local files, installed CLI validation of both real depots, missing-path rejection and uninstall. No graphical or hardware acceptance.'
    validation_exit_codes = @{}
}
$exe = Join-Path $destination 'skullgirls-main-menu.exe'
$userFiles = @{
    'rough-cut-audio.ini' = "effects 0.4`nmusic 0.3`nvoices 0.6`nsetting.OPT_INT_DIFFICULTY 3`n"
    'rough-cut-lessons.txt' = "Chapter1-Lesson1`nupgrade-preservation-fixture`n"
    'rough-cut-controls.ini' = "rough-cut-controls 1`n`"keyboard_slot_0`" `"0`"`n`"keyboard_slot_1`" `"1`"`n`"OPT_STR_LPKEY0`" `"Q Key`"`n`"end`" `"1`"`n"
}
$preserved = @{}
try {
    $silent = @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/SP-','/NOICONS','/TASKS=',"/DIR=`"$destination`"")
    $arguments = $silent + @("/DATA01=`"$Data01`"","/DATA02=`"$Data02`"","/LOG=`"$root\install-previous.log`"")
    $process = Start-Process -FilePath $PreviousInstaller -ArgumentList $arguments -WindowStyle Hidden -Wait -PassThru
    $receipt.previous_install_exit_code = $process.ExitCode
    if ($process.ExitCode -ne 0) { throw 'Previous installer failed' }
    $receipt.previous_exe_sha256 = (Get-FileHash -LiteralPath $exe).Hash.ToLowerInvariant()
    foreach ($name in $userFiles.Keys) {
        [IO.File]::WriteAllText((Join-Path $destination $name),$userFiles[$name],(New-Object Text.UTF8Encoding($false)))
    }
    foreach ($name in @($userFiles.Keys) + @('game-data.ini')) {
        $preserved[$name] = (Get-FileHash -LiteralPath (Join-Path $destination $name)).Hash.ToLowerInvariant()
    }
    # Omit DATA01/DATA02: upgrade must recover the previous installer's paths.
    $process = Start-Process -FilePath $CurrentInstaller -ArgumentList ($silent + "/LOG=`"$root\upgrade.log`"") -WindowStyle Hidden -Wait -PassThru
    $receipt.upgrade_exit_code = $process.ExitCode
    if ($process.ExitCode -ne 0) { throw 'Upgrade failed' }
    $receipt.current_exe_sha256 = (Get-FileHash -LiteralPath $exe).Hash.ToLowerInvariant()
    if ($receipt.current_exe_sha256 -eq $receipt.previous_exe_sha256) { throw 'Upgrade did not replace the previous executable' }
    foreach ($name in $preserved.Keys) {
        if ((Get-FileHash -LiteralPath (Join-Path $destination $name)).Hash.ToLowerInvariant() -ne $preserved[$name]) {
            throw "Upgrade changed the saved file: $name"
        }
    }
    $receipt.preserved_files = $preserved
    $installedChecklist = Join-Path $destination 'COMPLETION_CHECKLIST.md'
    Copy-Item -LiteralPath $installedChecklist -Destination (Join-Path $root 'installed-checklist.md')
    $receipt.checklist_sha256 = @{
        installed = (Get-FileHash -LiteralPath $installedChecklist).Hash.ToLowerInvariant()
        source = (Get-FileHash -LiteralPath $CurrentChecklist).Hash.ToLowerInvariant()
    }
    # Git checkout can change CRLF to LF between this PC and a package runner.
    # Compare strict UTF-8 text with only that conversion allowed; retain both
    # byte hashes and the installed file so a content mismatch stays inspectable.
    $utf8 = New-Object Text.UTF8Encoding($false,$true)
    $installedText = $utf8.GetString([IO.File]::ReadAllBytes($installedChecklist)).Replace("`r`n","`n")
    $sourceText = $utf8.GetString([IO.File]::ReadAllBytes($CurrentChecklist)).Replace("`r`n","`n")
    if ($installedText -cne $sourceText) {
        throw 'Upgrade did not install the current checklist'
    }
    $receipt.checklist_line_endings_only = $receipt.checklist_sha256.installed -ne $receipt.checklist_sha256.source
    if (-not (Test-Path -LiteralPath (Join-Path $destination 'licenses\Lua.txt'))) { throw 'Lua redistribution notice missing' }
    if (Get-ChildItem -LiteralPath $destination -Filter '*.gfs' -Recurse) { throw 'Installer copied original archives' }
    $checks = @(
        @{ name='configured'; arguments=@('--validate-data'); expected=0 },
        @{ name='data01'; arguments=@('--validate-data',"`"$Data01`""); expected=0 },
        @{ name='data02'; arguments=@('--validate-data',"`"$Data02`""); expected=0 },
        @{ name='missing'; arguments=@('--validate-data',"`"$root\missing-data`""); expected=1 }
    )
    foreach ($check in $checks) {
        $process = Start-Process -FilePath $exe -ArgumentList $check.arguments -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput (Join-Path $root ($check.name+'.log')) -RedirectStandardError (Join-Path $root ($check.name+'-error.log'))
        $receipt.validation_exit_codes[$check.name] = $process.ExitCode
        if ($process.ExitCode -ne $check.expected) { throw "Installed data check failed: $($check.name)" }
    }
    $receipt.status = 'passed'
} catch {
    $receipt.status = 'failed'
    $receipt.error = $_.Exception.Message
    throw
} finally {
    $uninstaller = Join-Path $destination 'unins000.exe'
    if (Test-Path -LiteralPath $uninstaller) {
        $process = Start-Process -FilePath $uninstaller -ArgumentList @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART') -WindowStyle Hidden -Wait -PassThru
        $receipt.uninstall_exit_code = $process.ExitCode
        if ($process.ExitCode -ne 0 -or (Test-Path -LiteralPath $exe)) { $receipt.status = 'failed'; $receipt.uninstall_error = 'Uninstall failed' }
        if ($preserved.Count -gt 0) {
            $receipt.retained_user_files = @{}
            foreach ($name in $userFiles.Keys) {
                $path = Join-Path $destination $name
                if (-not (Test-Path -LiteralPath $path) -or (Get-FileHash -LiteralPath $path).Hash.ToLowerInvariant() -ne $preserved[$name]) {
                    $receipt.status = 'failed'; $receipt.uninstall_error = "Uninstall removed or modified user file: $name"
                } else { $receipt.retained_user_files[$name] = $preserved[$name] }
            }
        }
    }
    $receipt.changed_original_archive_metadata = @()
    foreach ($path in $before.Keys) {
        $file = Get-Item -LiteralPath $path
        if ($file.Length -ne $before[$path][0] -or $file.LastWriteTimeUtc.Ticks -ne $before[$path][1]) { $receipt.changed_original_archive_metadata += $path }
    }
    if ($receipt.changed_original_archive_metadata.Count -ne 0) { $receipt.status = 'failed' }
    $receipt | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $root 'receipt.json') -Encoding utf8
}
if ($receipt.status -ne 'passed') { throw 'Windows upgrade check failed' }
$receipt | ConvertTo-Json -Depth 6
