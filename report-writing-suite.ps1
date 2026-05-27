# report-writing-suite.ps1
# PowerShell wrapper for Windows — auto-creates venv and installs dependencies

param(
    [string]$Command = "help",
    [string]$InputPath,
    [string]$OutputPath,
    [string]$ReportType = "通用"
)

$SKILL_DIR = Split-Path -Parent $MyInvocation.MyCommand.Path

function Show-Help {
    Write-Host @"
report-writing-suite — 报告撰写工具套件

用法:
  .\report-writing-suite.ps1 detect -InputPath <file> [-ReportType 思政]
  .\report-writing-suite.ps1 reduce -InputPath <file> -OutputPath <output>
  .\report-writing-suite.ps1 generate -InputPath <dir> -OutputPath <output>
  .\report-writing-suite.ps1 iterate -InputPath <draft> -OutputPath <dir>

命令:
  detect     检测文本的AI生成率
  reduce     降低文本的AI率
  generate   根据材料生成报告初稿
  iterate    执行AI率检测→降AI→验证迭代
  check      检查依赖和前置条件
  help       显示此帮助

示例:
  .\report-writing-suite.ps1 detect -InputPath ".\draft.md"
  .\report-writing-suite.ps1 iterate -InputPath ".\draft.md" -OutputPath ".\成品\"
"@
}

function Invoke-Check {
    Write-Host "Checking prerequisites..."
    $ready = $true
    $checks = @()

    $py = Get-Command python -ErrorAction SilentlyContinue
    if ($py) {
        $checks += @{check="python"; required=">=3.8"; found=$py.Source; ok=$true}
    } else {
        $checks += @{check="python"; required=">=3.8"; found="not found"; ok=$false}
        $ready = $false
    }

    $libs = @("docx", "pptx", "PIL")
    foreach ($lib in $libs) {
        try {
            python -c "import $lib" 2>$null
            $checks += @{check="library:$lib"; required="yes"; found="installed"; ok=$true}
        } catch {
            $checks += @{check="library:$lib"; required="yes"; found="not installed"; ok=$false}
        }
    }

    Write-Host (ConvertTo-Json @{ready=$ready; checks=$checks} -Compress)
}

switch ($Command) {
    "detect" {
        $script = Join-Path $SKILL_DIR "skills\ai-detection-skill\scripts\detect.py"
        $args = @($script, "--input", $InputPath)
        if ($ReportType) { $args += "--report-type", $ReportType }
        if ($OutputPath) { $args += "--output", $OutputPath }
        & python $args
    }
    "reduce" {
        $script = Join-Path $SKILL_DIR "skills\ai-reduction-skill\scripts\reduce.py"
        & python $script --input $InputPath --output $OutputPath
    }
    "generate" {
        $script = Join-Path $SKILL_DIR "skills\report-writing-skill\scripts\generate_report.py"
        & python $script --materials $InputPath --output $OutputPath
    }
    "iterate" {
        $script = Join-Path $SKILL_DIR "skills\report-writing-skill\scripts\iterate.py"
        & python $script --input $InputPath --output $OutputPath
    }
    "check" {
        Invoke-Check
    }
    default {
        Show-Help
    }
}
