# Script PowerShell para iniciar ambiente de desenvolvimento
# Executar com: .\scripts\start_dev.ps1

Write-Host "Iniciando ambiente de desenvolvimento do Microservico de Funcionarios..." -ForegroundColor Green

# Verificar se Docker esta rodando
try {
    docker info | Out-Null
    Write-Host "[OK] Docker verificado com sucesso" -ForegroundColor Green
} catch {
    Write-Host "[ERRO] Docker nao esta rodando. Por favor, inicie o Docker primeiro." -ForegroundColor Red
    exit 1
}

# Verificar Docker Compose
$dockerCompose = $null
if (Get-Command docker-compose -ErrorAction SilentlyContinue) {
    $dockerCompose = "docker-compose"
} elseif (docker compose version 2>$null) {
    $dockerCompose = "docker compose"
} else {
    Write-Host "[ERRO] Docker Compose nao esta instalado." -ForegroundColor Red
    exit 1
}

function Invoke-Compose {
    param([Parameter(ValueFromRemainingArguments = $true)][string[]]$Args)
    if ($dockerCompose -eq "docker-compose") {
        & docker-compose @Args
    } else {
        & docker compose @Args
    }
}

# Copiar arquivo de ambiente se nao existir
if (!(Test-Path .env)) {
    Write-Host "[INFO] Criando arquivo de configuracao (.env)..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "[OK] Arquivo .env criado a partir do .env.example" -ForegroundColor Green
    Write-Host "[INFO] Edite o arquivo .env se necessario" -ForegroundColor Cyan
} else {
    Write-Host "[OK] Arquivo .env ja existe" -ForegroundColor Green
}

# Criar diretorio de logs se nao existir
if (!(Test-Path logs)) {
    New-Item -ItemType Directory -Path logs | Out-Null
}
Write-Host "[OK] Diretorio de logs verificado" -ForegroundColor Green

# Parar containers existentes
Write-Host "[INFO] Parando containers existentes..." -ForegroundColor Yellow
Invoke-Compose down 2>$null

# Construir e iniciar containers
Write-Host "[INFO] Construindo e iniciando containers..." -ForegroundColor Yellow
Invoke-Compose up -d --build

# Aguardar servicos estarem prontos
Write-Host "[INFO] Aguardando servicos estarem prontos..." -ForegroundColor Yellow

# Aguardar MongoDB
Write-Host "  [INFO] Aguardando MongoDB..." -ForegroundColor Cyan
$timeout = 60
$counter = 0
do {
    Start-Sleep 2
    $counter += 2
    if ($counter -ge $timeout) {
        Write-Host "  [ERRO] Timeout aguardando MongoDB" -ForegroundColor Red
        Invoke-Compose logs mongodb
        exit 1
    }
} while (!(Invoke-Compose exec -T mongodb mongosh --eval "db.adminCommand('ping')" 2>$null))

Write-Host "  [OK] MongoDB pronto" -ForegroundColor Green

# Aguardar aplicacao
Write-Host "  [INFO] Aguardando aplicacao Python..." -ForegroundColor Cyan
$timeout = 60
$counter = 0
$apiPort = "8007"
if (Test-Path .env) {
    $portLine = Get-Content .env | Where-Object { $_ -match '^\s*API_PORT\s*=' } | Select-Object -First 1
    if ($portLine) { $apiPort = ($portLine -split '=', 2)[1].Trim() }
}
do {
    Start-Sleep 2
    $counter += 2
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:$apiPort/health" -UseBasicParsing -TimeoutSec 5
        if ($response.StatusCode -eq 200) { break }
    } catch {
        # Continuar tentando
    }
    if ($counter -ge $timeout) {
        Write-Host "  [ERRO] Timeout aguardando aplicacao" -ForegroundColor Red
        Invoke-Compose logs app
        exit 1
    }
} while ($true)

Write-Host "  [OK] Aplicacao pronta" -ForegroundColor Green

Write-Host ""
Write-Host "Ambiente de desenvolvimento iniciado com sucesso!" -ForegroundColor Green
Write-Host ""
Write-Host "Informacoes importantes:" -ForegroundColor Cyan
Write-Host "  Aplicacao:     http://localhost:$apiPort"
Write-Host "  Documentacao:  http://localhost:$apiPort/docs"
Write-Host "  Health Check:  http://localhost:$apiPort/health"
Write-Host "  MongoDB:       mongodb://localhost:27017"
Write-Host ""
Write-Host "Comandos uteis:" -ForegroundColor Cyan
Write-Host "  docker compose logs -f        # Ver logs em tempo real"
Write-Host "  docker compose logs app       # Ver logs da aplicacao"
Write-Host "  docker compose logs mongodb   # Ver logs do MongoDB"
Write-Host "  .\scripts\clean.ps1          # Limpar ambiente"
Write-Host ""
