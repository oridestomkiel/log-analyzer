# Log Analyzer

Ferramenta CLI em Python para analise de logs do Nginx com geracao de relatorios CSV.

## Recursos

- Parse de logs do Nginx no formato combined
- Extracao de: IP, timestamp, metodo HTTP, path, status code, tamanho da resposta, user agent
- Geracao de relatorios CSV com estatisticas detalhadas
- Suporte a filtragem por intervalo de datas
- Contagem por status code
- Top IPs com mais requisicoes
- Top paths mais acessados
- Modo detalhado com todos os logs parseados

## Requisitos

- Python 3.9+
- pip

## Instalacao

### Instalacao Local

```bash
# Clone o repositorio
git clone <repository-url>
cd log-analyzer

# Instale as dependencias
pip install -r requirements.txt
```

### Usando Make

```bash
make install
```

### Usando Docker

```bash
# Build da imagem
make docker-build

# Ou manualmente
docker build -t log-analyzer:latest .
```

## Uso

### CLI Basico

```bash
cd src
python analyzer.py /var/log/nginx/access.log
```

### Opcoes Disponiveis

```bash
python analyzer.py --help
```

**Opcoes:**

- `-o, --output FILE`: Caminho do arquivo CSV de saida (padrao: report.csv)
- `-d, --detailed`: Gerar CSV detalhado com todos os logs parseados
- `-s, --start-date DATE`: Data inicial para filtro (formato: YYYY-MM-DD)
- `-e, --end-date DATE`: Data final para filtro (formato: YYYY-MM-DD)
- `-t, --top NUM`: Numero de itens nos rankings (padrao: 10)

### Exemplos

**Analise basica:**
```bash
python analyzer.py /var/log/nginx/access.log -o relatorio.csv
```

**Analise com filtro de data:**
```bash
python analyzer.py access.log -s 2024-01-01 -e 2024-01-31 -o janeiro.csv
```

**Relatorio detalhado:**
```bash
python analyzer.py access.log -d -o logs_detalhados.csv
```

**Top 20 IPs e paths:**
```bash
python analyzer.py access.log -t 20 -o top20.csv
```

### Usando Make

```bash
# Executar analise
make run LOG_FILE=/var/log/nginx/access.log

# Com argumentos adicionais
make run LOG_FILE=/var/log/nginx/access.log ARGS="-o custom.csv -s 2024-01-01"
```

### Usando Docker

```bash
# Executar com Docker
make docker-run LOG_FILE=/path/to/access.log

# Ou manualmente
docker run --rm \
  -v /path/to/access.log:/logs/access.log \
  -v $(pwd)/output:/output \
  log-analyzer:latest /logs/access.log -o /output/report.csv
```

## Formato do Log Nginx

O analisador suporta o formato combined do Nginx:

```
log_format combined '$remote_addr - $remote_user [$time_local] '
                   '"$request" $status $body_bytes_sent '
                   '"$http_referer" "$http_user_agent"';
```

**Exemplo de linha de log:**
```
192.168.1.1 - - [01/Jan/2024:12:00:00 +0000] "GET /api/users HTTP/1.1" 200 1234 "-" "Mozilla/5.0"
```

## Formato do Relatorio CSV

O relatorio gerado contem:

### Secao de Estatisticas Gerais
- Total de requisicoes
- IPs unicos
- Total de bytes transferidos
- Tamanho medio de resposta

### Secao de Status Codes
- Contagem de requisicoes por codigo de status HTTP

### Secao Top IPs
- Ranking dos IPs com mais requisicoes

### Secao Top Paths
- Ranking dos paths mais acessados

### Modo Detalhado
Com a flag `-d/--detailed`, o CSV contera todas as linhas parseadas com as colunas:
- ip
- timestamp
- method
- path
- status
- size
- user_agent

## Desenvolvimento

### Executar Testes

```bash
# Usando pytest diretamente
python -m pytest tests/ -v

# Usando make
make test
```

### Linting

```bash
# Flake8
make check

# Pylint
make lint

# Black (formatacao)
make format
```

### Limpar Arquivos Gerados

```bash
make clean
```

## Estrutura do Projeto

```
log-analyzer/
├── src/
│   ├── __init__.py
│   ├── analyzer.py          # CLI principal
│   ├── parsers/
│   │   ├── __init__.py
│   │   └── nginx.py         # Parser de logs Nginx
│   └── report.py            # Gerador de relatorios CSV
├── tests/
│   ├── __init__.py
│   └── test_analyzer.py     # Testes unitarios
├── .github/
│   └── workflows/
│       └── ci.yml           # Pipeline CI/CD
├── requirements.txt         # Dependencias Python
├── Makefile                 # Comandos de automacao
├── Dockerfile               # Imagem Docker
├── .gitignore              # Arquivos ignorados pelo Git
├── .env.example            # Exemplo de variaveis de ambiente
├── LICENSE                 # Licenca MIT
└── README.md               # Documentacao
```

## CI/CD

O projeto inclui pipeline GitHub Actions que:

- Executa testes em Python 3.9, 3.10, 3.11 e 3.12
- Verifica linting com flake8 e black
- Testa build do Docker
- Gera relatorio de cobertura de codigo

## Variaveis de Ambiente

Copie `.env.example` para `.env` e ajuste conforme necessario:

```bash
cp .env.example .env
```

Variaveis disponiveis:
- `LOG_FILE`: Caminho padrao do arquivo de log
- `OUTPUT_DIR`: Diretorio de saida padrao
- `OUTPUT_FILE`: Nome do arquivo de saida padrao
- `START_DATE`: Data inicial padrao para filtros
- `END_DATE`: Data final padrao para filtros
- `TOP_LIMIT`: Numero de itens nos rankings
- `DETAILED_OUTPUT`: Habilitar saida detalhada

## Contribuindo

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/nova-funcionalidade`)
3. Commit suas mudancas (`git commit -m 'Adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/nova-funcionalidade`)
5. Abra um Pull Request

## Licenca

Este projeto esta licenciado sob a Licenca MIT - veja o arquivo [LICENSE](LICENSE) para detalhes.

## Autor

Log Analyzer Team

## Suporte

Para reportar bugs ou solicitar funcionalidades, abra uma issue no repositorio.
