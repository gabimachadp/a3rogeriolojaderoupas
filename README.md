# Moda.Store — Gestão de Estoque

## Funcionalidades
- Painel administrativo com saldos, variações que precisam de reposição e movimentações recentes.
- Consulta de produtos por nome, SKU ou código de barras.
- Cadastro de produtos com uma ou mais variações de tamanho/cor e estoque inicial.
- Registro de entradas e saídas por variação, com motivo e histórico auditável.
- Planilha demonstrativa com dados sintéticos e tabelas prontas para Power BI.

A interface é administrativa: não exibe vitrine, sacola, frente de caixa ou checkout. As entradas e saídas são registradas diretamente no estoque de cada variação (tamanho/cor), com validação para impedir saídas acima do saldo disponível.

Produtos podem ser cadastrados em `POST /api/products`. Movimentos podem ser consultados e registrados em `GET /api/inventory/movements` e `POST /api/inventory/movements`.

`Book.xlsx` contém dados sintéticos da empresa fictícia Moda.Store para análise no Power BI. Consulte [POWER_BI_GUIDE.md](POWER_BI_GUIDE.md) para tabelas, relacionamentos, medidas DAX e instruções para importar no Power BI Desktop.

## Pré-requisitos
- Windows 10/11 64 bits
- Virtualização habilitada e WSL 2 atualizado
- Docker Desktop com Docker Compose
- PowerShell
- Navegador moderno
- Power BI Desktop 64 bits é opcional para análise

Não é necessário instalar Python, Node.js ou PostgreSQL no Windows para executar o sistema. Os containers usam Python 3.12 para a API, Node.js 22 durante a compilação do frontend e PostgreSQL 16. Para requisitos de hardware, portas, estrutura da planilha e resolução de problemas, consulte [PRE_REQUISITOS.txt](PRE_REQUISITOS.txt).

## Inicialização
```powershell
cd C:\Users\iamga\Downloads\loja-roupas-pdv
docker compose up -d --build
docker compose ps
```

Em um banco novo, as migrações são aplicadas automaticamente. Aguarde o PostgreSQL aparecer como `healthy` em `docker compose ps`. O painel inicia sem dados demonstrativos; cadastre os produtos pela aba **Novo produto**.

### Dados de demonstração (opcional)
`Book.xlsx` contém dados sintéticos para demonstração e análise. Só importe se quiser carregar esses dados no banco:
```powershell
docker compose exec -T api python /workspace/scripts/import_excel.py /workspace/Book.xlsx
```
Essa importação cria registros demonstrativos de produtos, vendas e estoque; não a execute se quiser manter o banco apenas com os dados reais da loja. Para recriar a planilha sintética antes de importá-la, execute `docker compose exec -T api python /workspace/scripts/generate_data.py /workspace/Book.xlsx`.

Em volumes antigos, aplique somente as migrações ainda pendentes. A migração `003_import_external_keys.sql` remove colunas legadas de desconto; confira o estado do banco antes de executá-la para não descartar dados que ainda sejam necessários.

A aplicação estará disponível em:
- Frontend: http://localhost:5173
- API: http://localhost:8000/docs
- PostgreSQL: localhost:5432

O `Book.xlsx` contém dados sintéticos para demonstração e análise. As credenciais do Compose são apenas para desenvolvimento local; não exponha esses serviços publicamente nem use dados pessoais reais nessa configuração.

## Arquivos principais
- `Book.xlsx`: conjunto de dados demonstrativo para Excel e Power BI
- `backend/migrations`: schema, migrações e views de BI
- `backend/requirements.txt`: dependências Python da API e dos scripts de dados
- `scripts/generate_data.py`: geração reproduzível da planilha de demonstração
- `scripts/import_excel.py`: carga de cadastros, vendas e movimentos do Excel
- `backend/app/main.py`: API REST
- `frontend/src`: painel administrativo e controle de estoque
- `POWER_BI_GUIDE.md`: conexão Power BI
- `EXECUTAR.txt`: passo a passo para iniciar, verificar e encerrar o sistema
