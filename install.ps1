# PowerShell installer for token-diet-ai (Windows)
$ErrorActionPreference = "Stop"
$SkillName = "token-diet-ai"
$Src = Split-Path -Parent $MyInvocation.MyCommand.Path

foreach ($Dest in @(
  "$HOME\.claude\skills\$SkillName",
  "$HOME\.gemini\skills\$SkillName",
  "$HOME\.codex\skills\$SkillName"
)) {
  New-Item -ItemType Directory -Force -Path $Dest | Out-Null
  Copy-Item -Recurse -Force "$Src\*" $Dest
  Write-Host "[+] Installed $SkillName -> $Dest"
}
Write-Host "[+] Done! Run: python scripts\token_diet.py --bench"
