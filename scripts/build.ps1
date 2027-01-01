[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateSet("win-x64","win-x86","win-arm64")][string]$Rid,
    [Parameter(Mandatory)][string]$UpstreamSha,
    [Parameter(Mandatory)][string]$UpstreamVersion
)
$ErrorActionPreference = "Stop"
function Run-Checked {
    param([string]$Exe, [string[]]$Arguments)
    & $Exe @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Exe failed: $LASTEXITCODE" }
}
$root = Split-Path -Parent $PSScriptRoot
$src = Join-Path $root "hev-socks5-tunnel"
$out = Join-Path $root "dist"
if (!(Test-Path "$src/.git")) {
    Run-Checked git @("clone","--recursive","https://github.com/heiher/hev-socks5-tunnel.git",$src)
}
Run-Checked git @("-C",$src,"fetch","origin","--tags")
Run-Checked git @("-C",$src,"checkout","--detach",$UpstreamSha)
Run-Checked git @("-C",$src,"submodule","sync","--recursive")
Run-Checked git @("-C",$src,"submodule","update","--init","--recursive")
$arch = $Rid.Substring(4)
Push-Location $src
try {
    Run-Checked make @("clean","ARCH=$arch")
    Run-Checked make @("exec","ARCH=$arch")
    $exe = Join-Path $root "build/$Rid/hev-socks5-tunnel.exe"
    New-Item -ItemType Directory -Force (Split-Path $exe) | Out-Null
    Copy-Item "bin/hev-socks5-tunnel.exe" $exe
    Run-Checked make @("clean","ARCH=$arch")
    Run-Checked make @("shared","ARCH=$arch")
    Run-Checked python @("$PSScriptRoot/package.py","--source",$src,"--rid",$Rid,"--output",$out,"--sha",$UpstreamSha,"--tag",$UpstreamVersion,"--extra",$exe)
} finally { Pop-Location }
