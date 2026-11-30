# Fetch the per-champion Data Dragon files (the ones that carry spells) and
# merge them into data/raw/ddragon_champions.json.
#
# The combined champion.json is a compact record: name, title, blurb, info and
# stats — but no "spells". Those live in champion/<Name>.json, one request
# per champion. PowerShell is used for the download because Python's SSL
# certificate verification fails against ddragon on this machine.

$ErrorActionPreference = 'Continue'
$root = 'C:\Users\user\.minimax\sessions\mvs_c5c91de5723b440e953b85de375a8212\workspace\meme-codex'
$raw = Join-Path $root 'data\raw'
$out = Join-Path $raw 'ddragon_champions.json'
$spellsDir = Join-Path $raw 'ddragon_spells'
New-Item -ItemType Directory -Force -Path $spellsDir | Out-Null

$ver = '15.1.1'
$obj = Get-Content $out -Raw -Encoding UTF8 | ConvertFrom-Json
$names = $obj.data.PSObject.Properties.Name
Write-Output ("fetching spells for " + $names.Count + " champions")

$ok = 0; $fail = 0
foreach($n in $names){
  $f = Join-Path $spellsDir ($n + '.json')
  if(Test-Path $f){ $ok++; continue }
  try{
    $u = "https://ddragon.leagueoflegends.com/cdn/$ver/data/en_US/champion/$n.json"
    $resp = Invoke-WebRequest -Uri $u -UseBasicParsing -Headers @{'User-Agent'='Mozilla/5.0'} -TimeoutSec 40
    [System.IO.File]::WriteAllText($f, $resp.Content, (New-Object System.Text.UTF8Encoding $false))
    $ok++
  } catch { $fail++ }
  if(($ok + $fail) % 40 -eq 0){ Write-Output ("  $ok ok / $fail failed") }
}
Write-Output ("spells: $ok ok, $fail failed")
