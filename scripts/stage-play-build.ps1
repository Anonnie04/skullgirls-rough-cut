# Stage one validated Windows build without touching the installed game or user files.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$BuildDirectory,
    [Parameter(Mandatory)][string]$TestReport,
    [Parameter(Mandatory)][string]$BuildName,
    [Parameter(Mandatory)][ValidatePattern('^[0-9a-fA-F]{64}$')][string]$ExpectedSha256
)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).ProviderPath
$runtime = Join-Path $root 'runtime'
$build = (Resolve-Path -LiteralPath $BuildDirectory).ProviderPath
$app = 'skullgirls-main-menu.exe'
$source = Join-Path $build $app
$target = Join-Path $runtime $app
$report = Get-Item -LiteralPath $TestReport
$candidate = (Get-FileHash -LiteralPath $source).Hash.ToLowerInvariant()
if ($candidate -ne $ExpectedSha256 -or $report.LastWriteTimeUtc -lt (Get-Item -LiteralPath $source).LastWriteTimeUtc) {
    throw 'Candidate or test report changed. Verify the tested executable before staging.'
}
[xml]$results = Get-Content -LiteralPath $report.FullName -Raw
$suite = $results.testsuite
$inventory = ctest --test-dir $build --show-only=json-v1 | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or !$inventory.tests -or !($inventory.tests.name -contains 'voice-moves')) {
    throw 'Expected the asset-backed CTest inventory.'
}
if ([int]$suite.failures -or [int]$suite.skipped -or [int]$suite.disabled -or
    [int]$suite.tests -ne $inventory.tests.Count -or
    (Compare-Object $inventory.tests.name $suite.testcase.name) -or
    ($suite.testcase | Where-Object { $_.status -ne 'run' -or $_.failure -or $_.skipped })) {
    throw 'The report must contain a passing result for every configured test.'
}
function Test-PlayData([string]$Program, [string]$DataPath) {
    $arguments = '--validate-data'
    if ($DataPath) { $arguments += ' "' + $DataPath + '"' }
    $process = Start-Process -FilePath $Program -ArgumentList $arguments -WorkingDirectory $runtime -PassThru -Wait -WindowStyle Hidden
    if ($process.ExitCode -ne 0) { throw "Runtime data check failed for $Program $DataPath" }
}
foreach ($depot in 'data01','data02') { Test-PlayData $source (Join-Path $runtime $depot) }
$previous = (Get-FileHash -LiteralPath $target).Hash.ToLowerInvariant()
$backup = Join-Path $report.DirectoryName "previous-$previous"
New-Item -ItemType Directory -Path $backup -Force | Out-Null
foreach ($name in $app,'latest-build.json','LATEST-BUILD.txt') {
    $file = Join-Path $runtime $name
    if (Test-Path -LiteralPath $file) { Copy-Item -LiteralPath $file -Destination $backup -Force }
}
$staged = Join-Path $runtime ("candidate-" + [guid]::NewGuid().ToString('N') + ".exe")
try {
    Copy-Item -LiteralPath $source -Destination $staged
    if ((Get-FileHash -LiteralPath $staged).Hash -ne $candidate) { throw 'Candidate copy changed.' }
    [IO.File]::Replace($staged,$target,(Join-Path $backup 'replaced.exe'))
    try {
        Test-PlayData $target ''
        $desktop = [Environment]::GetFolderPath('Desktop')
        $linkPath = Join-Path $desktop 'Skullgirls - Play Latest.lnk'
        $shell = New-Object -ComObject WScript.Shell
        $link = $shell.CreateShortcut($linkPath)
        if ($link.TargetPath -ne $target -or $link.WorkingDirectory -ne $runtime -or $link.Arguments) {
            & (Join-Path $PSScriptRoot 'create-play-shortcut.ps1')
            $link = $shell.CreateShortcut($linkPath)
        }
        if ($link.TargetPath -ne $target -or $link.WorkingDirectory -ne $runtime -or $link.Arguments -or
            (Get-FileHash -LiteralPath $link.TargetPath).Hash -ne $candidate) { throw 'Shortcut verification failed.' }
        $record = [ordered]@{
            build=$BuildName
            status='passed_full_windows_suite'
            base_commit=(git -C $root rev-parse HEAD)
            application_sha256=$candidate
            previous_sha256=$previous
            ctests=[int]$suite.tests
            full_suite_rerun=$true
            test_report=$report.FullName
            test_report_sha256=(Get-FileHash -LiteralPath $report.FullName).Hash.ToLowerInvariant()
            shortcut=$linkPath
        }
        $record | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $runtime 'latest-build.json') -Encoding UTF8
        @($BuildName, 'Launch with Skullgirls - Play Latest or PLAY.cmd.',
          "Windows tests passed $($suite.tests)/$($suite.tests)", "Application SHA-256 $candidate") |
            Set-Content -LiteralPath (Join-Path $runtime 'LATEST-BUILD.txt') -Encoding UTF8
        $record | ConvertTo-Json
    } catch {
        foreach ($name in $app,'latest-build.json','LATEST-BUILD.txt') {
            $old = Join-Path $backup $name
            if (Test-Path -LiteralPath $old) { Copy-Item -LiteralPath $old -Destination $runtime -Force }
        }
        throw
    }
} finally {
    if (Test-Path -LiteralPath $staged) { Remove-Item -LiteralPath $staged }
}
