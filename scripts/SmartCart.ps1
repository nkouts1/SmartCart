param(
    [ValidateSet('Start','Stop','Restart','Backup')][string]$Action = 'Start',
    [switch]$NoBrowser
)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $root
$runtimeFile = Join-Path $root '.local/runtime.json'
$python = Join-Path $root 'backend/.venv/Scripts/python.exe'
$pg = Join-Path $root '.local/pgsql/bin'
$pgData = Join-Path $root '.local/pgdata'
. "$PSScriptRoot/Env.ps1"

function Test-OwnedProcess($entry) {
    try {
        $process = Get-Process -Id $entry.id -ErrorAction Stop
        if ($null -eq $process.StartTime) { return $false }
        return ($process.StartTime.ToUniversalTime().Ticks.ToString() -eq $entry.startTicks -and $process.Path -eq $entry.path)
    } catch { return $false }
}
function Stop-Entries($entries) {
    $reverse = @($entries)
    [array]::Reverse($reverse)
    foreach ($entry in $reverse) {
        if (Test-OwnedProcess $entry) { Stop-Process -Id $entry.id -ErrorAction Stop }
    }
}
function Save-Entries($entries) {
    ConvertTo-Json -InputObject @($entries) | Set-Content -LiteralPath $runtimeFile
}
function Process-Entry([int]$processId, [string]$expectedPath) {
    $process = Get-Process -Id $processId -ErrorAction Stop
    return @{id=$process.Id; startTicks=$process.StartTime.ToUniversalTime().Ticks.ToString(); path=$expectedPath}
}
function Wait-Healthy([string]$url) {
    for ($attempt=0; $attempt -lt 40; $attempt++) {
        try {
            $response=Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 2
            if ($response.StatusCode -eq 200) { return }
        } catch { }
        Start-Sleep -Milliseconds 500
    }
    throw "Service not healthy: $url. See .local logs."
}
function Stop-App {
    if (Test-Path -LiteralPath $runtimeFile) {
        # Direct assignment preserves JSON array semantics in Windows PowerShell 5.
        $entries = Get-Content -Raw -LiteralPath $runtimeFile | ConvertFrom-Json
        Stop-Entries $entries
        Remove-Item -LiteralPath $runtimeFile
    }
    if (Test-Path "$pg/pg_ctl.exe") {
        & "$pg/pg_ctl.exe" -D $pgData status *> $null
        if ($LASTEXITCODE -eq 0) {
            & "$pg/pg_ctl.exe" -D $pgData -m fast -w stop
            if ($LASTEXITCODE -ne 0) { throw 'Database stop failed.' }
        }
    }
    Write-Host 'SmartCart stopped. Database files retained.'
}
function Start-App {
    $nodeCommand = Get-Command node -ErrorAction SilentlyContinue
    $node = if ($nodeCommand) { $nodeCommand.Source } elseif (Test-Path '.local/node-path.txt') {
        (Get-Content -Raw '.local/node-path.txt').Trim()
    } else { throw 'Node.js 24 LTS is required.' }
    if (-not (Test-Path $python)) { throw 'Backend virtual environment missing. See README.' }
    if (-not (Test-Path 'frontend/.next/BUILD_ID')) { throw 'Build frontend first. See README.' }
    if (Test-Path -LiteralPath $runtimeFile) {
        $entries = Get-Content -Raw -LiteralPath $runtimeFile | ConvertFrom-Json
        $active = @($entries | Where-Object { Test-OwnedProcess $_ })
        if ($active.Count -gt 0) {
            if ($active.Count -eq $entries.Count -and $entries.Count -ge 2) {
                Wait-Healthy 'http://127.0.0.1:8000/readyz'
                Wait-Healthy 'http://127.0.0.1:3000'
                Write-Host 'SmartCart is already running.'
                if (-not $NoBrowser) { Start-Process 'http://localhost:3000' }
                return
            }
            throw 'Partial previous session detected. Run Stop SmartCart, then Start.'
        }
    }
    foreach ($port in @(8000,3000)) {
        $socket=New-Object System.Net.Sockets.TcpClient
        try {
            $socket.Connect('127.0.0.1',$port)
            throw "Port $port is already occupied. Stop the other service first."
        } catch [System.Net.Sockets.SocketException] { } finally { $socket.Dispose() }
    }
    New-Item -ItemType Directory -Force -Path .local | Out-Null
    if (Test-Path "$pg/pg_ctl.exe") {
        & "$pg/pg_ctl.exe" -D $pgData status *> $null
        if ($LASTEXITCODE -ne 0) {
            & "$pg/pg_ctl.exe" -D $pgData -l "$root/.local/postgres.log" -w start
            if ($LASTEXITCODE -ne 0) { throw 'Database start failed.' }
        }
    }
    Push-Location backend
    try {
        & $python -m alembic upgrade head
        if ($LASTEXITCODE -ne 0) { throw 'Migration failed. Application was not started.' }
    } finally { Pop-Location }
    $entries=@()
    try {
        $api=Start-Process -FilePath $python -ArgumentList '-m uvicorn app.main:app --host 127.0.0.1 --port 8000' -WorkingDirectory "$root/backend" -WindowStyle Hidden -PassThru -RedirectStandardOutput "$root/.local/api.log" -RedirectStandardError "$root/.local/api-error.log"
        $entries += Process-Entry $api.Id $python
        Save-Entries $entries
        Wait-Healthy 'http://127.0.0.1:8000/readyz'
        # Windows venv Python redirects to a child server process.
        foreach ($child in @(Get-CimInstance Win32_Process -Filter "ParentProcessId = $($api.Id)")) {
            if ($child.ExecutablePath -like '*python*.exe') {
                $entries += Process-Entry $child.ProcessId $child.ExecutablePath
            }
        }
        Save-Entries $entries
        $env:API_URL='http://127.0.0.1:8000'
        $env:NEXT_TELEMETRY_DISABLED='1'
        $web=Start-Process -FilePath $node -ArgumentList 'node_modules/next/dist/bin/next start --hostname 127.0.0.1 --port 3000' -WorkingDirectory "$root/frontend" -WindowStyle Hidden -PassThru -RedirectStandardOutput "$root/.local/web.log" -RedirectStandardError "$root/.local/web-error.log"
        $entries += Process-Entry $web.Id $node
        Save-Entries $entries
        Wait-Healthy 'http://127.0.0.1:3000'
    } catch {
        Stop-Entries $entries
        if (Test-Path -LiteralPath $runtimeFile) { Remove-Item -LiteralPath $runtimeFile }
        throw
    }
    Write-Host 'SmartCart ready at http://localhost:3000'
    if (-not $NoBrowser) { Start-Process 'http://localhost:3000' }
}
function Backup-App {
    if (-not (Test-Path "$pg/pg_dump.exe")) { throw 'Portable pg_dump missing. See README for installed PostgreSQL tools.' }
    New-Item -ItemType Directory -Force -Path backups | Out-Null
    $target=Join-Path $root ('backups/smartcart-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff') + '.dump')
    $env:PGPASSWORD=$env:DB_PASSWORD
    try {
        & "$pg/pg_dump.exe" -h $env:DB_HOST -p $env:DB_PORT -U $env:DB_USER -d $env:DB_NAME -Fc -f $target
        if ($LASTEXITCODE -ne 0) { throw 'Database backup failed.' }
        & "$pg/pg_restore.exe" --list $target *> $null
        if ($LASTEXITCODE -ne 0) { throw 'Backup archive validation failed.' }
    } finally { Remove-Item Env:PGPASSWORD -ErrorAction SilentlyContinue }
    Write-Host "Backup created: $target"
}
switch ($Action) {
    'Start' { Start-App }
    'Stop' { Stop-App }
    'Restart' { Stop-App; Start-App }
    'Backup' { Backup-App }
}
