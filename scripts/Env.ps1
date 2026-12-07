# Dot-source this file before native CLI commands. It never evaluates .env as code.
$smartCartRoot = Split-Path $PSScriptRoot -Parent
$smartCartEnv = Join-Path $smartCartRoot '.env'
if (-not (Test-Path -LiteralPath $smartCartEnv)) { throw 'Missing .env; copy .env.example and configure local PostgreSQL.' }
foreach ($smartCartLine in Get-Content -LiteralPath $smartCartEnv) {
    if ($smartCartLine -match '^(DB_HOST|DB_PORT|DB_USER|DB_NAME|DB_PASSWORD|DATABASE_URL|POSTGRES_PASSWORD)=(.*)$') {
        [Environment]::SetEnvironmentVariable($matches[1], $matches[2], 'Process')
    }
}
