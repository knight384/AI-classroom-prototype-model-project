# Validates topology with sample inputs and leaves the Docker daemon untouched.
$ErrorActionPreference = 'Stop'
$compose = Join-Path $PSScriptRoot 'compose.yaml'
$example = Join-Path $PSScriptRoot '.env.example'
$json = docker compose --env-file $example -f $compose config --format json
if ($LASTEXITCODE -ne 0) { throw 'Compose configuration could not be rendered.' }
$spec = $json | ConvertFrom-Json -AsHashtable
$services = $spec.services
if ($services.Count -ne 5 -or $services.worker.deploy.replicas -ne 1) {
    throw 'Expected one worker replica and five staging services.'
}
foreach ($name in @('api', 'worker', 'migrations', 'checkpoint-init')) {
    if ($services[$name].ports) { throw "$name publishes a port." }
}
$web = $services.web
if ($web.ports.Count -ne 1 -or $web.ports[0].host_ip -ne '127.0.0.1') {
    throw 'Web must bind one loopback port.'
}
if ($web.environment.AUTH_ENABLE_TEST_SIGNUPS -ne 'false' -or
    ($web.environment.Keys | Where-Object { $_ -match 'SECRET|GEMINI|DATABASE|SIGNING' })) {
    throw 'Web staging environment violates credential or registration boundaries.'
}
if ($services.worker.depends_on.migrations.condition -ne 'service_completed_successfully' -or
    $services.worker.depends_on['checkpoint-init'].condition -ne 'service_completed_successfully' -or
    $web.depends_on.api.condition -ne 'service_healthy') {
    throw 'Staging dependencies must wait for initialization and readiness.'
}
Write-Output 'Staging topology verified.'