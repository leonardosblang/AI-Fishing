Param(
  [string]$TokenPath = "",
  [string]$Root = (Resolve-Path (Join-Path $PSScriptRoot ".."))
)

$ErrorActionPreference = "Stop"

$apiDir = Join-Path $Root "api"
$modelsDir = Join-Path $Root "models"
$hf = Join-Path $apiDir ".venv\Scripts\hf.exe"
if (-not (Test-Path $hf)) { $hf = "hf" }

if ($env:HUGGINGFACE_HUB_TOKEN) {
  $token = $env:HUGGINGFACE_HUB_TOKEN
} elseif ($TokenPath -and (Test-Path $TokenPath)) {
  $token = Get-Content -Raw -Path $TokenPath
} else {
  Write-Error "Set HUGGINGFACE_HUB_TOKEN or pass -TokenPath <file>."
}

Write-Host "Logging into Hugging Face via 'hf auth login'"
& $hf auth login --token $token | Out-Null

$downloads = @(
  @{ repo = "black-forest-labs/FLUX.1-schnell"; dir = (Join-Path $modelsDir "flux\weights") },
  @{ repo = "microsoft/trellis-image-large";   dir = (Join-Path $modelsDir "trellis") },
  @{ repo = "Tencent-Hunyuan/Hunyuan3D-2.1";   dir = (Join-Path $modelsDir "hunyuan3d") },
  @{ repo = "stabilityai/stable-fast-3d";      dir = (Join-Path $modelsDir "stable-fast-3d\weights") }
)

foreach ($d in $downloads) {
  $dest = $d.dir
  New-Item -ItemType Directory -Force -Path $dest | Out-Null
  Write-Host "Downloading $($d.repo) -> $dest"
  & $hf download $d.repo --local-dir $dest
}

$gltfpack = Join-Path $Root "tools\gltfpack\gltfpack.exe"
$envFile = Join-Path $apiDir ".env"
$envExample = Join-Path $apiDir ".env.example"
if (-not (Test-Path $envFile) -and (Test-Path $envExample)) {
  Copy-Item $envExample $envFile
}
if (Test-Path $envFile) {
  $content = Get-Content $envFile -Raw
  if ($content -notmatch "^FISH_AI_GLPFPACK_PATH=.*" -and (Test-Path $gltfpack)) {
    Add-Content $envFile "FISH_AI_GLPFPACK_PATH=..\tools\gltfpack\gltfpack.exe"
  }
}

Write-Host "All downloads attempted. Verify sizes in: $modelsDir"
