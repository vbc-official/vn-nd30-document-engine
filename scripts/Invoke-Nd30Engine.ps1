<#
.SYNOPSIS
    PowerShell wrapper for the vn-nd30-document-engine CLI tools.
.DESCRIPTION
    Dispatches build, audit, spec, and html operations for Nghi dinh 30/2020/ND-CP
    administrative documents using pure Python 3.12 stdlib and Node.js.
.PARAMETER Action
    Action to run: build, audit, spec, or html.
.PARAMETER InputPath
    Path to the JSON document spec (or .docx file for audit).
.PARAMETER OutputPath
    Path to the output .docx or .html file.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [ValidateSet("build", "audit", "spec", "html")]
    [string]$Action,

    [Parameter(Position = 1)]
    [string]$InputPath,

    [Parameter(Position = 2)]
    [string]$OutputPath,

    [string]$PythonExe = "python"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

switch ($Action) {
    "build" {
        if (-not $InputPath -or -not $OutputPath) {
            throw "build requires -InputPath and -OutputPath"
        }
        & $PythonExe (Join-Path $ScriptDir "build_nd30_docx.py") -i $InputPath -o $OutputPath
        exit $LASTEXITCODE
    }
    "audit" {
        if (-not $InputPath) {
            throw "audit requires -InputPath <.docx>"
        }
        & $PythonExe (Join-Path $ScriptDir "audit_nd30_docx.py") $InputPath
        exit $LASTEXITCODE
    }
    "spec" {
        $specScript = Join-Path $ScriptDir "nd30_spec_check.ts"
        if ($InputPath) {
            & node $specScript -i $InputPath
        } else {
            & node $specScript
        }
        exit $LASTEXITCODE
    }
    "html" {
        if (-not $InputPath -or -not $OutputPath) {
            throw "html requires -InputPath and -OutputPath"
        }
        & node (Join-Path $ScriptDir "nd30_html_export.js") -i $InputPath -o $OutputPath
        exit $LASTEXITCODE
    }
}
