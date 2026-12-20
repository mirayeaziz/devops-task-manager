# Starts SonarQube, creates a SonarQube token, then starts Jenkins (configured as code).
# Run from the repo root:  .\scripts\start-ci.ps1
$ErrorActionPreference = 'Stop'

function Get-EnvMap { $m = @{}; Get-Content .env | Where-Object { $_ -match '^\s*([^#=]+)=(.*)$' } | ForEach-Object { $m[$Matches[1].Trim()] = $Matches[2].Trim() }; $m }
function Set-EnvValue($key, $value) {
  $lines = @(Get-Content .env | Where-Object { $_ -notmatch "^$key=" }); $lines += "$key=$value"
  $lines | Set-Content .env -Encoding ascii
}

$envs = Get-EnvMap
if (-not $envs.JENKINS_ADMIN_PASSWORD) { Set-EnvValue 'JENKINS_ADMIN_PASSWORD' ("Jk" + (Get-Random -Minimum 100000 -Maximum 999999)) }

Write-Host "Starting SonarQube..."
docker compose -f docker-compose.jenkins.yml --env-file .env up -d sonarqube
do { Start-Sleep 5; $s = try { (Invoke-RestMethod http://localhost:9000/api/system/status).status } catch { 'starting' }; Write-Host "  SonarQube: $s" } while ($s -ne 'UP')

$envs = Get-EnvMap
if (-not $envs.SONAR_TOKEN -or $envs.SONAR_TOKEN -eq 'not-set') {
  # first run: default admin/admin -> change password, create token
  $sonarPass = "Sonar" + (Get-Random -Minimum 100000 -Maximum 999999) + "!aA"
  $basic = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes('admin:admin'))
  try { Invoke-RestMethod -Method Post "http://localhost:9000/api/users/change_password?login=admin&previousPassword=admin&password=$sonarPass" -Headers @{Authorization="Basic $basic"} | Out-Null; Set-EnvValue 'SONAR_ADMIN_PASSWORD' $sonarPass } catch { Write-Host "  (admin password already changed)" }
  $envs = Get-EnvMap
  $basic = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("admin:$($envs.SONAR_ADMIN_PASSWORD)"))
  $tok = (Invoke-RestMethod -Method Post "http://localhost:9000/api/user_tokens/generate?name=jenkins-$(Get-Random)" -Headers @{Authorization="Basic $basic"}).token
  Set-EnvValue 'SONAR_TOKEN' $tok
  Write-Host "  SonarQube token created and saved to .env"
}

Write-Host "Building and starting Jenkins..."
docker compose -f docker-compose.jenkins.yml --env-file .env up -d --build jenkins
$envs = Get-EnvMap
Write-Host "`nJenkins:   http://localhost:8090   user: admin   password: $($envs.JENKINS_ADMIN_PASSWORD)" -ForegroundColor Green
Write-Host "SonarQube: http://localhost:9000   user: admin   password: $($envs.SONAR_ADMIN_PASSWORD)" -ForegroundColor Green
