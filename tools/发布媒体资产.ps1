# 发布媒体资产到 GitHub Releases
#
# 用法（在仓库根目录）：
#   $env:GITHUB_TOKEN = 'ghp_xxx'          # 或 gho_xxx，需要有 repo 权限
#   pwsh -File tools/发布媒体资产.ps1 -Tag media-selfmade-v1 -Name '自录课程视频' -Files 'D:\path\a.mp4','D:\path\b.mp4'
#
# 说明：
# - GitHub Release 单个附件上限 2 GB，整库建议不超过 5 GB。
# - 只上传自己拥有版权的文件；第三方课程请链接原始出处。
# - 已存在的同名附件会自动跳过。

param(
    [Parameter(Mandatory = $true)][string]$Tag,
    [Parameter(Mandatory = $true)][string]$Name,
    [string[]]$Files = @(),
    [string]$FileList = '',   # 每行一个文件路径的文本文件（适合文件很多时）
    [string]$Repo = 'taimagongjie/cloud-computing-mastery',
    [string]$Body = ''
)

$ErrorActionPreference = 'Stop'
if (-not $env:GITHUB_TOKEN) { throw '请先设置 $env:GITHUB_TOKEN' }
if ($FileList) { $Files = @($Files) + @(Get-Content -LiteralPath $FileList -Encoding UTF8 | Where-Object { $_.Trim() }) }
if (-not $Files -or $Files.Count -eq 0) { throw '没有要上传的文件（-Files 或 -FileList）' }

$headers = @{
    Authorization          = "Bearer $($env:GITHUB_TOKEN)"
    Accept                 = 'application/vnd.github+json'
    'X-GitHub-Api-Version' = '2022-11-28'
}

# 1. 找到或创建 release
$release = $null
try {
    $release = Invoke-RestMethod -Headers $headers -Uri "https://api.github.com/repos/$Repo/releases/tags/$Tag"
} catch {
    $release = Invoke-RestMethod -Headers $headers -Method Post -Uri "https://api.github.com/repos/$Repo/releases" `
        -ContentType 'application/json' `
        -Body (@{ tag_name = $Tag; name = $Name; body = $Body; target_commitish = 'main' } | ConvertTo-Json)
    Write-Host "已创建 release: $Tag"
}

# 2. 已存在的附件
$existing = @{}
if ($release.assets) { $release.assets | ForEach-Object { $existing[$_.name] = $true } }

# 3. 逐个上传
$uploadUrl = "https://uploads.github.com/repos/$Repo/releases/$($release.id)/assets"
$i = 0
foreach ($f in $Files) {
    $i++
    if (-not (Test-Path -LiteralPath $f)) { Write-Warning "跳过（不存在）: $f"; continue }
    $item = Get-Item -LiteralPath $f
    if ($existing.ContainsKey($item.Name)) { Write-Host "[$i/$($Files.Count)] 已存在，跳过: $($item.Name)"; continue }
    if ($item.Length -gt 2GB) { Write-Warning "跳过（超过 2GB 上限）: $($item.Name)"; continue }
    $ext = $item.Extension.TrimStart('.').ToLower()
    $contentType = switch ($ext) {
        'mp4' { 'video/mp4' } 'mkv' { 'video/x-matroska' } 'webm' { 'video/webm' }
        'srt' { 'text/plain; charset=utf-8' } 'zip' { 'application/zip' }
        default { 'application/octet-stream' }
    }
    Write-Host "[$i/$($Files.Count)] 上传 $($item.Name) ($([math]::Round($item.Length/1MB,1)) MB) ..."
    # 用 Invoke-WebRequest 而不是 curl：Windows 下 curl 对中文文件名/URL 支持不稳
    $r = Invoke-WebRequest -Uri "${uploadUrl}?name=$([uri]::EscapeDataString($item.Name))" `
        -Method Post `
        -Headers @{ Authorization = "Bearer $($env:GITHUB_TOKEN)"; Accept = 'application/vnd.github+json' } `
        -ContentType $contentType `
        -InFile $item.FullName
    if ($r.StatusCode -notin @(200, 201)) { throw "上传失败 HTTP $($r.StatusCode) : $($item.Name)" }
}
Write-Host '完成。'
