param(
    [string]$RepoName = "steel-structure-design-cn",
    [ValidateSet("public", "private")]
    [string]$Visibility = "private"
)

$ErrorActionPreference = "Stop"

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Error "未检测到 git，请先安装 Git for Windows。"
}
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
    Write-Error "未检测到 GitHub CLI (gh)，请先安装：winget install GitHub.cli"
}

gh auth status 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "当前尚未登录 GitHub CLI，正在启动登录..." -ForegroundColor Yellow
    gh auth login
}

if (-not (Test-Path ".git")) {
    git init -b main
}
git add .
git commit -m "feat: initial commit with steel-structure-design-cn skill, converter CLI, and 3D dual-code portal frame viewer"

$visFlag = if ($Visibility -eq "public") { "--public" } else { "--private" }
gh repo create $RepoName $visFlag --source=. --remote=origin --push
Write-Host "仓库已创建并推送完成！" -ForegroundColor Green
