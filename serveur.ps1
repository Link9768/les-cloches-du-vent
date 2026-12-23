# Petit serveur local : ouvre le jeu dans le navigateur. Fermer la fenetre pour arreter.
$racine = Join-Path $PSScriptRoot 'game'
if (-not (Test-Path $racine)) { $racine = $PSScriptRoot }
$racine = [IO.Path]::GetFullPath($racine)
$types = @{ '.html'='text/html; charset=utf-8'; '.js'='text/javascript'; '.json'='application/json'; '.webp'='image/webp' }
$serveur = $null
foreach ($port in 8123..8133) {
  try { $s = New-Object Net.HttpListener; $s.Prefixes.Add("http://localhost:$port/"); $s.Start(); $serveur = $s; break } catch {}
}
if (-not $serveur) { Write-Host "Impossible de demarrer le serveur."; exit 1 }
$adresse = "http://localhost:$port/"
Write-Host "Le jeu est ouvert sur $adresse"
Write-Host "Laisse cette fenetre ouverte pendant que tu joues."
if (-not $env:SANS_NAVIGATEUR) { Start-Process $adresse }
while ($serveur.IsListening) {
  $c = $serveur.GetContext()
  try {
    $chemin = [Uri]::UnescapeDataString($c.Request.Url.AbsolutePath).TrimStart('/')
    if (-not $chemin) { $chemin = 'index.html' }
    $f = [IO.Path]::GetFullPath((Join-Path $racine $chemin))
    if ($f.StartsWith($racine + [IO.Path]::DirectorySeparatorChar) -and (Test-Path $f -PathType Leaf)) {
      $octets = [IO.File]::ReadAllBytes($f)
      $t = $types[[IO.Path]::GetExtension($f)]; if ($t) { $c.Response.ContentType = $t }
      $c.Response.ContentLength64 = $octets.Length
      $c.Response.OutputStream.Write($octets, 0, $octets.Length)
    } else { $c.Response.StatusCode = 404 }
  } catch {} finally { try { $c.Response.Close() } catch {} }
}
