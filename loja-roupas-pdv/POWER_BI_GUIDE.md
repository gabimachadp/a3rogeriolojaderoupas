# Moda.Store — Excel e Power BI

## Conjunto de dados

`Book.xlsx` é uma pasta de trabalho pronta para importar no Power BI Desktop. Cada aba de dados é uma Tabela do Excel com cabeçalhos, filtros e tipos apropriados. A aba `VENDAS` tem granularidade de item vendido e mais de mil registros; um mesmo pedido pode aparecer em várias linhas. Os dados são sintéticos e descrevem a empresa fictícia Moda.Store.

| Aba | Granularidade / conteúdo |
|---|---|
| `VENDAS` | Uma linha por item de pedido: pedido, data, produto/SKU, cliente, vendedor, pagamento, unidades, preço, custo e margem |
| `RESUMO_VENDAS` | Uma linha por pedido, com total e quantidade de unidades |
| `PRODUTOS` | Uma linha por variação/SKU, com categoria, marca, fornecedor, custo, preço e estoque |
| `CLIENTES` | Cadastro demonstrativo e localização |
| `VENDEDORES` | Equipe comercial |
| `FORNECEDORES` | Fornecedores fictícios |
| `PAGAMENTOS` | Formas de pagamento |
| `CATEGORIAS` | Categorias de produto |
| `MOVIMENTOS_ESTOQUE` | Entradas e saídas por SKU e data |
| `ESTOQUE` | Posição atual e quantidade vendida acumulada por SKU |
| `RESUMO_PRODUTOS` | Quantidade vendida, pedidos, faturamento, custo, margem e saldo por SKU |
| `CALENDARIO` | Calendário de datas para análise temporal |
| `LEIA-ME` | Escopo, período e observações sobre os dados |

Para recriar o conjunto de dados (usa semente fixa e gera os mesmos registros):
```powershell
docker compose exec api python /workspace/scripts/generate_data.py /workspace/Book.xlsx
```

## Importar o Excel no Power BI Desktop

1. Abra o Power BI Desktop e escolha **Obter dados > Pasta de trabalho do Excel**.
2. Selecione `Book.xlsx` e, no Navegador, marque as tabelas/abas necessárias. Para relatórios de vendas, use `VENDAS`, `PRODUTOS`, `CLIENTES`, `VENDEDORES`, `PAGAMENTOS` e `CALENDARIO`.
3. Escolha **Transformar dados**. Defina `Data` das abas `VENDAS`, `MOVIMENTOS_ESTOQUE` e `RESUMO_VENDAS` como **Data** (remova a hora para coincidir com `CALENDARIO[Data]`), quantidades como número inteiro e valores financeiros como número decimal/moeda. Selecione **Fechar e aplicar**.
4. Na exibição Modelo, crie relações Muitos para Um, com filtro em uma direção, pelas chaves abaixo. Use `VENDAS` como fato de vendas e não some `RESUMO_VENDAS` junto dela no mesmo cálculo, pois isso duplicaria valores.
5. Marque `CALENDARIO[Data]` como tabela de datas e crie visuais usando as medidas abaixo.

### Relacionamentos sugeridos

- `VENDAS[SKU]` (*): `PRODUTOS[SKU]` (1)
- `VENDAS[ID_Cliente]` (*): `CLIENTES[ID_Cliente]` (1)
- `VENDAS[ID_Vendedor]` (*): `VENDEDORES[ID_Vendedor]` (1)
- `VENDAS[Forma_Pagamento]` (*): `PAGAMENTOS[Nome]` (1)
- `VENDAS[Data]` (*): `CALENDARIO[Data]` (1)
- `MOVIMENTOS_ESTOQUE[SKU]` (*): `PRODUTOS[SKU]` (1)
- `MOVIMENTOS_ESTOQUE[Data]` (*): `CALENDARIO[Data]` (1)
- `PRODUTOS[ID_Fornecedor]` (*): `FORNECEDORES[ID_Fornecedor]` (1)
- `PRODUTOS[Categoria]` (*): `CATEGORIAS[Categoria]` (1)

As tabelas `ESTOQUE` e `RESUMO_PRODUTOS` são resumos para conferência. Se relacioná-las ao modelo, use `SKU` e evite combinar suas métricas agregadas com totais da fato sem considerar a granularidade.

### Medidas DAX

```DAX
Faturamento = SUM(VENDAS[Total_Venda])

Unidades Vendidas = SUM(VENDAS[Quantidade])

Pedidos = DISTINCTCOUNT(VENDAS[ID_Venda])

Ticket Médio = DIVIDE([Faturamento], [Pedidos])

Margem Bruta = SUM(VENDAS[Margem_Bruta])

Produtos Vendidos = DISTINCTCOUNT(VENDAS[SKU])

Saldo em Estoque = SUM(ESTOQUE[Estoque_Atual])

Unidades de Entrada =
CALCULATE(
    SUM(MOVIMENTOS_ESTOQUE[Quantidade]),
    MOVIMENTOS_ESTOQUE[Tipo] = "ENTRADA"
)

Unidades de Saída =
CALCULATE(
    SUM(MOVIMENTOS_ESTOQUE[Quantidade]),
    MOVIMENTOS_ESTOQUE[Tipo] = "SAIDA"
)
```

### Páginas de relatório sugeridas

- **Resumo:** cartões de faturamento, pedidos, ticket médio e margem; linha de faturamento mensal.
- **Produtos:** unidades vendidas e faturamento por categoria, produto e SKU.
- **Estoque:** saldo por SKU, produtos para reposição e entradas/saídas por período.
- **Clientes:** faturamento e pedidos por cidade/estado.
- **Operação:** vendas por vendedor e forma de pagamento.

## Conexão direta ao PostgreSQL

Também é possível conectar o Power BI ao banco do sistema por **Obter dados > Banco de dados PostgreSQL**:

- Host: `localhost`
- Porta: `5432`
- Banco: `loja_roupas`
- Usuário: `loja`
- Senha local de desenvolvimento: `loja123`
- Modo: **Importar**

Selecione `public.vw_bi_fato_vendas`, `public.vw_bi_dim_produtos`, `public.vw_bi_dim_clientes`, `public.vw_bi_dim_calendario`, `public.vw_bi_dim_vendedores` e `public.vw_bi_dim_pagamentos`. A view de vendas não contém desconto; o valor do item é calculado pelo preço cadastrado e pela quantidade. Os dados de entrega do pedido também estão disponíveis na view de vendas.

Medidas equivalentes no modelo PostgreSQL:
```DAX
Faturamento = SUM(vw_bi_fato_vendas[valor_liquido])
Margem Bruta = SUM(vw_bi_fato_vendas[margem_lucro])
Custo = SUM(vw_bi_fato_vendas[custo_total])
Pedidos = DISTINCTCOUNT(vw_bi_fato_vendas[id_venda])
Ticket Médio = DIVIDE([Faturamento], [Pedidos])
Unidades Vendidas = SUM(vw_bi_fato_vendas[quantidade])
```

> Este repositório fornece a pasta de trabalho preparada e o modelo de dados/medidas para criar o relatório. O arquivo `.pbix` deve ser salvo pelo Power BI Desktop após importar os dados e montar as páginas.
