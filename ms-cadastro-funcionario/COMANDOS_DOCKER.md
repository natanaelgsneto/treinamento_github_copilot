# Comandos Docker

Execute os comandos deste guia a partir da pasta `ms-cadastro-funcionario`.

## Docker Desktop no Windows

```powershell
Start-Process "C:\Users\Natan\AppData\Local\Programs\DockerDesktop\Docker Desktop.exe"
```

Abre o Docker Desktop e inicia o ambiente necessário para executar containers no Windows.

```powershell
docker info
```

Exibe informações do daemon Docker e confirma se o Docker está ativo.

```powershell
docker version
```

Mostra as versões do cliente Docker e do daemon.

## Ambiente principal

```powershell
docker compose up -d
```

Cria e inicia a API e o MongoDB em segundo plano usando `docker-compose.yml`.

```powershell
docker compose up -d --build
```

Reconstrói a imagem da aplicação e inicia todos os serviços. Use após alterar o Dockerfile, dependências ou código da aplicação.

```powershell
docker compose ps
```

Lista os containers do projeto, seus estados, portas e health checks.

```powershell
docker compose ps -a
```

Inclui containers parados na lista.

```powershell
docker compose stop
```

Para os containers sem remover os containers, redes ou volumes.

```powershell
docker compose start
```

Inicia novamente os containers que foram criados anteriormente e estão parados.

```powershell
docker compose restart
```

Reinicia todos os serviços do ambiente principal.

```powershell
docker compose restart app
```

Reinicia somente o container da API.

```powershell
docker compose down
```

Para e remove os containers e a rede criada pelo Compose. Os dados do MongoDB permanecem no volume `mongodb_data`.

```powershell
docker compose down -v
```

Para os containers e remove também os volumes. Isso apaga os dados persistidos do MongoDB.

## Logs e diagnóstico

```powershell
docker compose logs
```

Exibe os logs acumulados de todos os serviços.

```powershell
docker compose logs -f app
```

Acompanha em tempo real os logs da API.

```powershell
docker compose logs -f mongodb
```

Acompanha em tempo real os logs do MongoDB.

```powershell
docker compose logs --tail=100 app
```

Exibe apenas as últimas 100 linhas de log da API.

```powershell
docker compose config
```

Valida e mostra a configuração final usada pelo Docker Compose.

```powershell
docker compose top
```

Mostra os processos em execução dentro dos containers do projeto.

## Execução dentro dos containers

```powershell
docker compose exec app bash
```

Abre um terminal Bash dentro do container da API.

```powershell
docker compose exec mongodb mongosh
```

Abre o shell interativo do MongoDB.

```powershell
docker compose exec mongodb mongosh funcionarios_db
```

Abre o shell do MongoDB já conectado ao banco `funcionarios_db`.

```powershell
docker compose exec mongodb mongosh funcionarios_db --eval "db.funcionarios.find().pretty()"
```

Lista os documentos da coleção `funcionarios`.

```powershell
docker compose exec app python -m pytest
```

Executa os testes Python dentro do container da API.

```powershell
docker compose exec app env
```

Lista as variáveis de ambiente configuradas no container da API.

## Imagens e containers Docker

```powershell
docker ps
```

Lista apenas os containers atualmente em execução.

```powershell
docker ps -a
```

Lista todos os containers, inclusive os parados.

```powershell
docker images
```

Lista as imagens disponíveis localmente.

```powershell
docker image ls
```

Outra forma de listar as imagens locais.

```powershell
docker build -t ms-cadastro-funcionario .
```

Constrói uma imagem da API com a tag `ms-cadastro-funcionario` usando o `Dockerfile` da pasta atual.

```powershell
docker run --rm ms-cadastro-funcionario
```

Executa a imagem da aplicação uma vez e remove o container ao final. Use apenas em testes isolados, pois o compose já configura MongoDB e portas.

```powershell
docker stats
```

Mostra em tempo real CPU, memória, rede e entrada/saída dos containers.

```powershell
docker inspect ms-cadastro-funcionario-app-1
```

Exibe a configuração técnica completa do container da API.

```powershell
docker inspect funcionarios-mongodb
```

Exibe a configuração técnica completa do container do MongoDB.

## Volumes

```powershell
docker volume ls
```

Lista os volumes Docker existentes.

```powershell
docker volume inspect ms-cadastro-funcionario_mongodb_data
```

Mostra detalhes e localização do volume usado pelo MongoDB.

```powershell
docker compose exec mongodb mongodump --db funcionarios_db --archive=/data/funcionarios.archive
```

Cria um backup do banco dentro do volume de dados do MongoDB.

```powershell
docker compose exec mongodb mongorestore --db funcionarios_db --archive=/data/funcionarios.archive
```

Restaura o banco usando o arquivo de backup criado no container.

## Redes

```powershell
docker network ls
```

Lista todas as redes Docker.

```powershell
docker network inspect ms-cadastro-funcionario_default
```

Exibe os containers e detalhes da rede padrão criada pelo Compose.

## Limpeza

```powershell
docker container prune
```

Remove containers parados. Solicita confirmação antes da remoção.

```powershell
docker image prune
```

Remove imagens locais que não estão sendo usadas por nenhum container.

```powershell
docker volume prune
```

Remove volumes locais não utilizados. Use com cuidado, pois pode apagar dados não associados a containers ativos.

```powershell
docker system prune
```

Remove containers parados, redes não utilizadas e imagens não utilizadas.

```powershell
docker system prune -a --volumes
```

Limpeza completa: remove containers, redes, imagens, caches e volumes não utilizados. Pode apagar dados persistidos.

## SonarQube

```powershell
docker compose -f docker-compose.sonar.yml up -d
```

Inicia o SonarQube e o PostgreSQL em segundo plano.

```powershell
docker compose -f docker-compose.sonar.yml ps
```

Verifica o estado dos containers do SonarQube.

```powershell
docker compose -f docker-compose.sonar.yml logs -f sonarqube
```

Acompanha os logs do SonarQube.

```powershell
docker compose -f docker-compose.sonar.yml down
```

Para e remove os containers do SonarQube e mantém os volumes.

## Acesso rápido

- Swagger da API: http://localhost:8007/docs
- API: http://localhost:8007
- MongoDB: `localhost:27017`
- SonarQube: http://localhost:9000
