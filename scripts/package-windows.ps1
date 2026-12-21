param(
    [string]$Version = '0.1.0-preview.10',
    [string]$BuildDirectory = (Join-Path $PSScriptRoot '../build-release'),
    [string]$OutputDirectory = (Join-Path $PSScriptRoot '../build-release-packages'),
    [string]$InnoCompiler = 'C:\Program Files (x86)\Inno Setup 6\ISCC.exe'
)
$ErrorActionPreference = 'Stop'
if ($Version -notmatch '^\d+\.\d+\.\d+(-[a-z0-9.]+)?$') { throw 'Invalid release version' }
$root = Split-Path $PSScriptRoot -Parent
$output = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDirectory)
$payload = Join-Path $output "payload-$Version"
if (Test-Path -LiteralPath $payload) { throw 'Use a fresh packaging output directory.' }
New-Item -ItemType Directory -Path $payload -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $BuildDirectory 'Release/skullgirls-main-menu.exe') -Destination $payload
$exe = [IO.File]::ReadAllBytes((Join-Path $payload 'skullgirls-main-menu.exe'))
if ([BitConverter]::ToUInt16($exe, [BitConverter]::ToInt32($exe, 60) + 4) -ne 0x8664) {
    throw 'The installer requires an x64 executable.'
}
Copy-Item -LiteralPath (Join-Path $root 'packaging/windows/README.txt') -Destination $payload
& (Join-Path $PSScriptRoot 'prepare-controllers.ps1') -Architecture x64 -Destination $payload
$vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio/Installer/vswhere.exe'
$vs = & $vswhere -latest -products '*' -property installationPath
$redist = Get-ChildItem -LiteralPath (Join-Path $vs 'VC/Redist/MSVC') -Directory |
    Where-Object { $_.Name -match '^\d+\.\d+\.\d+$' } |
    Sort-Object { [version]$_.Name } -Descending | Select-Object -First 1
$crt = Join-Path $redist.FullName 'x64/Microsoft.VC143.CRT'
if (-not (Test-Path -LiteralPath $crt)) { throw 'Visual C++ x64 redistribution files not found' }
Copy-Item -Path (Join-Path $crt '*.dll') -Destination $payload
New-Item -ItemType Directory -Path (Join-Path $payload 'licenses') | Out-Null
Copy-Item -LiteralPath (Join-Path $BuildDirectory 'curl-COPYING.txt') -Destination (Join-Path $payload 'licenses/curl.txt')
Copy-Item -LiteralPath (Join-Path $root 'third_party/ggpo/LICENSE') -Destination (Join-Path $payload 'licenses/GGPO.txt')
Copy-Item -LiteralPath (Join-Path $root 'third_party/lua/COPYRIGHT') -Destination (Join-Path $payload 'licenses/Lua.txt')
Copy-Item -LiteralPath (Join-Path $root 'COMPLETION_CHECKLIST.md') -Destination (Join-Path $payload 'COMPLETION_CHECKLIST.md')
Copy-Item -LiteralPath (Join-Path $root 'src/third_party/FAudio.h') -Destination (Join-Path $payload 'licenses/FAudio-header.txt')
foreach ($file in Get-ChildItem -LiteralPath $payload -Recurse -File) {
    if ($file.Extension -in '.gfs','.gbs','.dds','.foit','.art') { throw "Game asset in payload: $($file.Name)" }
}
& $InnoCompiler "/DAppVersion=$Version" "/DPayloadDir=$payload" "/DReleaseDir=$output" (Join-Path $root 'packaging/windows/rough-cut.iss')
if ($LASTEXITCODE -ne 0) { throw 'Installer compilation failed' }
$installer = Join-Path $output "Skullgirls-Rough-Cut-$Version-windows-x64-setup.exe"
$hash = (Get-FileHash -LiteralPath $installer -Algorithm SHA256).Hash.ToLowerInvariant()
"$hash  $([IO.Path]::GetFileName($installer))" | Set-Content -LiteralPath (Join-Path $output 'SHA256SUMS.txt') -Encoding ascii
Write-Host "Built $installer"
