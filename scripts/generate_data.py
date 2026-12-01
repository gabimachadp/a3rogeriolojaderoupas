from __future__ import annotations

import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
from openpyxl.worksheet.table import Table, TableStyleInfo

BASE = Path(__file__).resolve().parents[1]
OUTPUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else BASE / 'Book.xlsx'
SEED = 20261130
ORDER_COUNT = 1500

FAMILIES = [
    ('Camiseta Básica', 'Camiseta', 25.00, 49.90, ['P', 'M', 'G'], ['Preta', 'Branca']),
    ('Calça Jeans', 'Calça', 65.00, 129.90, ['38', '40', '42'], ['Azul', 'Preta']),
    ('Vestido Midi', 'Vestido', 55.00, 119.90, ['P', 'M', 'G'], ['Vermelho', 'Preto']),
    ('Moletom', 'Blusa', 70.00, 149.90, ['M', 'G', 'GG'], ['Cinza', 'Rosa']),
    ('Short Jeans', 'Short', 35.00, 79.90, ['36', '38', '40'], ['Azul', 'Preto']),
    ('Saia Midi', 'Saia', 40.00, 89.90, ['P', 'M', 'G'], ['Bege', 'Preta']),
    ('Regata Canelada', 'Regata', 18.00, 39.90, ['P', 'M', 'G'], ['Branca', 'Verde']),
    ('Jaqueta Jeans', 'Jaqueta', 90.00, 189.90, ['M', 'G', 'GG'], ['Azul', 'Preta']),
    ('Calça Legging', 'Calça', 30.00, 69.90, ['P', 'M', 'G'], ['Preta', 'Vinho']),
    ('Blusa Cropped', 'Blusa', 22.00, 54.90, ['P', 'M', 'G'], ['Rosa', 'Branca']),
    ('Camisa Linho', 'Camisa', 48.00, 99.90, ['P', 'M', 'G'], ['Areia', 'Azul']),
    ('Blazer Alfaiataria', 'Blazer', 110.00, 229.90, ['M', 'G', 'GG'], ['Preto', 'Bege']),
    ('Cardigan Tricot', 'Blusa', 58.00, 124.90, ['P', 'M', 'G'], ['Creme', 'Caramelo']),
    ('Body Manga Longa', 'Body', 32.00, 74.90, ['P', 'M', 'G'], ['Preto', 'Verde']),
    ('Calça Pantalona', 'Calça', 52.00, 114.90, ['38', '40', '42'], ['Preta', 'Verde']),
    ('Saia Plissada', 'Saia', 42.00, 94.90, ['P', 'M', 'G'], ['Rosa', 'Preta']),
    ('Vestido Floral', 'Vestido', 62.00, 134.90, ['P', 'M', 'G'], ['Azul', 'Verde']),
    ('Jaqueta Corta-Vento', 'Jaqueta', 78.00, 169.90, ['M', 'G', 'GG'], ['Lilás', 'Preta']),
    ('Bermuda Sarja', 'Short', 38.00, 84.90, ['38', '40', '42'], ['Caqui', 'Azul']),
    ('Trench Coat', 'Casaco', 135.00, 279.90, ['M', 'G'], ['Areia', 'Preto']),
    ('Top Esportivo', 'Fitness', 24.00, 59.90, ['P', 'M', 'G'], ['Rosa', 'Preto']),
    ('Legging Fitness', 'Fitness', 36.00, 84.90, ['P', 'M', 'G'], ['Preto', 'Azul']),
    ('Camisa Oversized', 'Camisa', 45.00, 104.90, ['M', 'G', 'GG'], ['Branca', 'Verde']),
    ('Vestido Chemise', 'Vestido', 68.00, 144.90, ['P', 'M', 'G'], ['Azul', 'Areia']),
    ('Suéter Gola Alta', 'Blusa', 54.00, 119.90, ['P', 'M', 'G'], ['Vinho', 'Creme']),
    ('Calça Cargo', 'Calça', 59.00, 124.90, ['38', '40', '42'], ['Verde', 'Preta']),
    ('Saída de Praia', 'Praia', 34.00, 79.90, ['P', 'M', 'G'], ['Branca', 'Coral']),
    ('Kimono Estampado', 'Praia', 47.00, 109.90, ['P', 'M', 'G'], ['Coral', 'Azul']),
    ('Pijama Americano', 'Pijama', 43.00, 94.90, ['P', 'M', 'G'], ['Lilás', 'Azul']),
]

PAYMENTS = ['Pix', 'Crédito', 'Débito', 'Dinheiro']
STATES = ['SP', 'RJ', 'MG', 'PR', 'SC', 'RS', 'BA', 'GO']
CITIES = {
    'SP': ['São Paulo', 'Campinas', 'Santos'],
    'RJ': ['Rio de Janeiro', 'Niterói'],
    'MG': ['Belo Horizonte', 'Uberlândia'],
    'PR': ['Curitiba', 'Londrina'],
    'SC': ['Florianópolis', 'Joinville'],
    'RS': ['Porto Alegre', 'Caxias do Sul'],
    'BA': ['Salvador', 'Feira de Santana'],
    'GO': ['Goiânia', 'Anápolis'],
}


def build_workbook() -> dict[str, pd.DataFrame]:
    rng = random.Random(SEED)
    suppliers = [
        {
            'ID_Fornecedor': f'FOR-{number:03}',
            'Nome': f'Fornecedor Demonstração {number:02}',
            'Documento': f'DEMO-FOR-{number:03}',
            'Telefone': f'(11) 90000-{number:04}',
            'Email': f'fornecedor{number:02}@example.com',
            'Ativo': True,
        }
        for number in range(1, 13)
    ]
    products: list[dict] = []
    for product_number, (name, category, cost, price, sizes, colors) in enumerate(FAMILIES, start=1):
        supplier_id = suppliers[(product_number - 1) % len(suppliers)]['ID_Fornecedor']
        for variation_number in range(2):
            size = sizes[variation_number % len(sizes)]
            color = colors[variation_number % len(colors)]
            sku = f'MS-{product_number:03}-{variation_number + 1:02}'
            products.append({
                'ID_Produto': f'MS-P{product_number:03}',
                'SKU': sku,
                'Nome_Produto': name,
                'Categoria': category,
                'Marca': 'Moda.Store',
                'ID_Fornecedor': supplier_id,
                'Tamanho': size,
                'Cor': color,
                'Preco_Custo': round(cost * (1 + variation_number * 0.03), 2),
                'Preco_Venda': price,
                'Estoque_Minimo': 5 + product_number % 5,
            })

    clients = []
    for number in range(1, 181):
        state = STATES[(number - 1) % len(STATES)]
        clients.append({
            'ID_Cliente': f'CLI-{number:04}',
            'Nome': f'Cliente Demonstração {number:04}',
            'Documento': f'DEMO-CLI-{number:04}',
            'Telefone': f'(11) 90000-{number:04}',
            'Email': f'cliente{number:04}@example.com',
            'Cidade': CITIES[state][(number - 1) % len(CITIES[state])],
            'Estado': state,
            'Data_Cadastro': datetime(2023, 1, 1) + timedelta(days=(number * 11) % 1000),
        })
    sellers = [
        {'ID_Vendedor': f'VEN-{number:02}', 'Nome': f'Vendedor Demonstração {number:02}', 'Ativo': True}
        for number in range(1, 11)
    ]
    payments = [{'ID_Pagamento': number, 'Nome': name} for number, name in enumerate(PAYMENTS, start=1)]
    categories = [{'Categoria': name} for name in sorted({product['Categoria'] for product in products})]

    start_date = datetime(2024, 1, 1)
    end_date = datetime(2026, 11, 30)
    date_range = (end_date - start_date).days
    sales: list[dict] = []
    order_summaries: list[dict] = []
    sold_by_sku = {product['SKU']: 0 for product in products}
    for order_number in range(1, ORDER_COUNT + 1):
        order_id = f'MS-V{order_number:06}'
        sale_date = start_date + timedelta(days=rng.randint(0, date_range))
        customer = rng.choice(clients)
        seller = rng.choice(sellers)
        payment = rng.choice(PAYMENTS)
        line_count = rng.choices([1, 2, 3, 4], weights=[10, 42, 38, 10], k=1)[0]
        chosen = rng.sample(products, k=line_count)
        order_lines = []
        for line_number, product in enumerate(chosen, start=1):
            quantity = rng.choices([1, 2, 3], weights=[68, 27, 5], k=1)[0]
            line_total = round(product['Preco_Venda'] * quantity, 2)
            sold_by_sku[product['SKU']] += quantity
            order_lines.append({
                'ID_Item': f'{order_id}-I{line_number:02}',
                'ID_Venda': order_id,
                'Data': sale_date,
                'ID_Produto': product['ID_Produto'],
                'SKU': product['SKU'],
                'ID_Cliente': customer['ID_Cliente'],
                'ID_Vendedor': seller['ID_Vendedor'],
                'Forma_Pagamento': payment,
                'Quantidade': quantity,
                'Valor_Unitario': product['Preco_Venda'],
                'Custo_Unitario': product['Preco_Custo'],
                'Total_Venda': line_total,
                'Margem_Bruta': round((product['Preco_Venda'] - product['Preco_Custo']) * quantity, 2),
            })
        order_total = round(sum(line['Total_Venda'] for line in order_lines), 2)
        for line in order_lines:
            line['Total_Pedido'] = order_total
            sales.append(line)
        order_summaries.append({
            'ID_Venda': order_id,
            'Data': sale_date,
            'ID_Cliente': customer['ID_Cliente'],
            'ID_Vendedor': seller['ID_Vendedor'],
            'Forma_Pagamento': payment,
            'Quantidade_Itens': sum(line['Quantidade'] for line in order_lines),
            'Total_Pedido': order_total,
        })

    for product in products:
        sold = sold_by_sku[product['SKU']]
        initial = sold + rng.randint(18, 45)
        product['Estoque_Inicial'] = initial
        product['Quantidade_Estoque'] = initial - sold

    inventory_movements = []
    for product in products:
        inventory_movements.append({
            'ID_Movimento': f'ENT-{product["SKU"]}',
            'Data': datetime(2023, 12, 15),
            'SKU': product['SKU'],
            'ID_Produto': product['ID_Produto'],
            'ID_Fornecedor': product['ID_Fornecedor'],
            'Tipo': 'ENTRADA',
            'Quantidade': product['Estoque_Inicial'],
            'Observacao': 'Recebimento inicial de demonstração',
        })
    for line in sales:
        inventory_movements.append({
            'ID_Movimento': f'SAI-{line["ID_Item"]}',
            'Data': line['Data'],
            'SKU': line['SKU'],
            'ID_Produto': line['ID_Produto'],
            'ID_Fornecedor': '',
            'Tipo': 'SAIDA',
            'Quantidade': line['Quantidade'],
            'Observacao': f'Venda {line["ID_Venda"]}',
        })
    inventory_movements.sort(key=lambda movement: (movement['Data'], movement['ID_Movimento']))

    sold_summary = {}
    for line in sales:
        summary = sold_summary.setdefault(line['SKU'], {
            'Quantidade_Vendida': 0,
            'Faturamento': 0.0,
            'Custo_Total': 0.0,
            'Margem_Bruta': 0.0,
            'Pedidos': set(),
        })
        summary['Quantidade_Vendida'] += line['Quantidade']
        summary['Faturamento'] += line['Total_Venda']
        summary['Custo_Total'] += line['Custo_Unitario'] * line['Quantidade']
        summary['Margem_Bruta'] += line['Margem_Bruta']
        summary['Pedidos'].add(line['ID_Venda'])

    stock_rows = []
    product_summary = []
    for product in products:
        summary = sold_summary[product['SKU']]
        stock_rows.append({
            'SKU': product['SKU'],
            'ID_Produto': product['ID_Produto'],
            'Nome_Produto': product['Nome_Produto'],
            'Categoria': product['Categoria'],
            'Tamanho': product['Tamanho'],
            'Cor': product['Cor'],
            'Estoque_Inicial': product['Estoque_Inicial'],
            'Quantidade_Vendida': summary['Quantidade_Vendida'],
            'Estoque_Atual': product['Quantidade_Estoque'],
            'Estoque_Minimo': product['Estoque_Minimo'],
            'Situacao': 'Repor' if product['Quantidade_Estoque'] <= product['Estoque_Minimo'] else 'Disponível',
        })
        product_summary.append({
            'SKU': product['SKU'],
            'ID_Produto': product['ID_Produto'],
            'Nome_Produto': product['Nome_Produto'],
            'Categoria': product['Categoria'],
            'Quantidade_Vendida': summary['Quantidade_Vendida'],
            'Pedidos': len(summary['Pedidos']),
            'Faturamento': round(summary['Faturamento'], 2),
            'Custo_Total': round(summary['Custo_Total'], 2),
            'Margem_Bruta': round(summary['Margem_Bruta'], 2),
            'Estoque_Atual': product['Quantidade_Estoque'],
        })

    calendar = []
    day = datetime(2023, 12, 15)
    while day.date() <= end_date.date():
        calendar.append({
            'Data': day,
            'Ano': day.year,
            'Mes': day.month,
            'Nome_Mes': day.strftime('%B'),
            'Ano_Mes': day.strftime('%Y-%m'),
            'Trimestre': f'T{(day.month - 1) // 3 + 1}',
            'Dia': day.day,
            'Dia_Semana': day.strftime('%A'),
            'Fim_De_Semana': day.weekday() >= 5,
        })
        day += timedelta(days=1)

    total_sales = round(sum(sale['Total_Pedido'] for sale in order_summaries), 2)
    total_units = sum(sale['Quantidade_Itens'] for sale in order_summaries)
    metrics = [
        ('Empresa', 'Moda.Store (empresa fictícia para demonstração; todos os dados são sintéticos)'),
        ('Período das vendas', '01/01/2024 a 30/11/2026'),
        ('Pedidos distintos', ORDER_COUNT),
        ('Linhas de itens vendidos', len(sales)),
        ('Unidades vendidas', total_units),
        ('Faturamento simulado (R$)', total_sales),
        ('Variações de produto', len(products)),
        ('Clientes demonstrativos', len(clients)),
        ('Vendedores', len(sellers)),
        ('Fornecedores', len(suppliers)),
        ('Pagamentos', len(payments)),
        ('Uso no Power BI', 'Importe as abas como tabelas e relacione pelos IDs/SKU conforme POWER_BI_GUIDE.md'),
        ('Observação', 'Registros e contatos são fictícios; não representam uma empresa ou pessoas reais.'),
    ]

    return {
        'LEIA-ME': pd.DataFrame(metrics, columns=['Campo', 'Informação']),
        'CATEGORIAS': pd.DataFrame(categories),
        'FORNECEDORES': pd.DataFrame(suppliers),
        'CLIENTES': pd.DataFrame(clients),
        'VENDEDORES': pd.DataFrame(sellers),
        'PAGAMENTOS': pd.DataFrame(payments),
        'PRODUTOS': pd.DataFrame(products),
        'VENDAS': pd.DataFrame(sales),
        'RESUMO_VENDAS': pd.DataFrame(order_summaries),
        'ESTOQUE': pd.DataFrame(stock_rows),
        'RESUMO_PRODUTOS': pd.DataFrame(product_summary),
        'MOVIMENTOS_ESTOQUE': pd.DataFrame(inventory_movements),
        'CALENDARIO': pd.DataFrame(calendar),
    }


def write_workbook(sheets: dict[str, pd.DataFrame]) -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(OUTPUT, engine='openpyxl', datetime_format='yyyy-mm-dd hh:mm') as writer:
        for sheet_name, dataframe in sheets.items():
            dataframe.to_excel(writer, sheet_name=sheet_name, index=False)
            worksheet = writer.sheets[sheet_name]
            worksheet.freeze_panes = 'A2'
            worksheet.sheet_view.showGridLines = False
            if not dataframe.empty and len(dataframe.columns):
                last_column = worksheet.cell(row=1, column=len(dataframe.columns)).column_letter
                last_row = len(dataframe) + 1
                table = Table(displayName=f'T_{sheet_name.replace("-", "_")}', ref=f'A1:{last_column}{last_row}')
                table.tableStyleInfo = TableStyleInfo(
                    name='TableStyleMedium2',
                    showFirstColumn=False,
                    showLastColumn=False,
                    showRowStripes=True,
                    showColumnStripes=False,
                )
                worksheet.add_table(table)
                worksheet.auto_filter.ref = f'A1:{last_column}{last_row}'
            for column_index, column_name in enumerate(dataframe.columns, start=1):
                values = [str(column_name)] + [str(value) for value in dataframe[column_name].head(100)]
                width = min(max(max(map(len, values)) + 2, 12), 34)
                worksheet.column_dimensions[worksheet.cell(row=1, column=column_index).column_letter].width = width
                label = str(column_name).lower()
                if any(term in label for term in ('preco', 'valor', 'total', 'faturamento', 'custo', 'margem')):
                    for row_index in range(2, len(dataframe) + 2):
                        worksheet.cell(row=row_index, column=column_index).number_format = '"R$" #,##0.00'
                elif label == 'data' or label.endswith('_cadastro'):
                    for row_index in range(2, len(dataframe) + 2):
                        worksheet.cell(row=row_index, column=column_index).number_format = 'dd/mm/yyyy hh:mm'


if __name__ == '__main__':
    sheets = build_workbook()
    write_workbook(sheets)
    print(f'Planilha criada: {OUTPUT}')
    print(f'Pedidos: {ORDER_COUNT}; linhas em VENDAS: {len(sheets["VENDAS"])}')
