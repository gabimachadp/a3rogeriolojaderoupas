from pathlib import Path
import os
import sys

import pandas as pd
from sqlalchemy import create_engine, text

BASE = Path(__file__).resolve().parents[1]
source = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else BASE / 'Book.xlsx'
database_url = os.getenv('DATABASE_URL', 'postgresql+psycopg://loja:loja123@localhost:5432/loja_roupas')
engine = create_engine(database_url)


def value(row, column, default=None):
    item = row.get(column, default)
    if item is None or pd.isna(item):
        return default
    return item


def string_value(row, column, default=''):
    item = value(row, column, default)
    return default if item is None else str(item).strip()


def optional_string(row, column):
    item = value(row, column)
    return None if item is None else str(item).strip()


def date_value(item):
    return pd.to_datetime(item).to_pydatetime()


with pd.ExcelFile(source) as workbook:
    sheets = set(workbook.sheet_names)
    products = pd.read_excel(workbook, sheet_name='PRODUTOS')
    sales = pd.read_excel(workbook, sheet_name='VENDAS')
    clients = pd.read_excel(workbook, sheet_name='CLIENTES') if 'CLIENTES' in sheets else pd.DataFrame()
    sellers = pd.read_excel(workbook, sheet_name='VENDEDORES') if 'VENDEDORES' in sheets else pd.DataFrame()
    suppliers = pd.read_excel(workbook, sheet_name='FORNECEDORES') if 'FORNECEDORES' in sheets else pd.DataFrame()
    movements = pd.read_excel(workbook, sheet_name='MOVIMENTOS_ESTOQUE') if 'MOVIMENTOS_ESTOQUE' in sheets else pd.DataFrame()

with engine.begin() as con:
    category_ids = {}
    category_names = set(products['Categoria'].dropna().astype(str))
    if 'CATEGORIAS' in sheets:
        category_names.update(pd.read_excel(source, sheet_name='CATEGORIAS')['Categoria'].dropna().astype(str))
    for name in sorted(category_names):
        category_ids[name] = con.execute(text("""
            INSERT INTO categorias(nome) VALUES (:nome)
            ON CONFLICT(nome) DO UPDATE SET nome=EXCLUDED.nome
            RETURNING id
        """), {'nome': name}).scalar_one()

    supplier_ids = {}
    for _, row in suppliers.iterrows():
        external_id = string_value(row, 'ID_Fornecedor')
        name = string_value(row, 'Nome')
        supplier_id = con.execute(text("""
            SELECT id FROM fornecedores WHERE nome=:nome ORDER BY id LIMIT 1
        """), {'nome': name}).scalar_one_or_none()
        if supplier_id is None:
            supplier_id = con.execute(text("""
                INSERT INTO fornecedores(nome,documento,telefone,email,ativo)
                VALUES (:nome,:documento,:telefone,:email,:ativo)
                RETURNING id
            """), {
                'nome': name,
                'documento': optional_string(row, 'Documento'),
                'telefone': optional_string(row, 'Telefone'),
                'email': optional_string(row, 'Email'),
                'ativo': bool(value(row, 'Ativo', True)),
            }).scalar_one()
        supplier_ids[external_id] = supplier_id

    brand_ids = {}
    if 'Marca' in products.columns:
        for name in sorted(set(products['Marca'].dropna().astype(str))):
            brand_ids[name] = con.execute(text("""
                INSERT INTO marcas(nome) VALUES (:nome)
                ON CONFLICT(nome) DO UPDATE SET nome=EXCLUDED.nome
                RETURNING id
            """), {'nome': name}).scalar_one()

    product_ids = {}
    variation_ids = {}
    for _, row in products.iterrows():
        external_id = string_value(row, 'ID_Produto')
        name = string_value(row, 'Nome_Produto')
        category_id = category_ids[string_value(row, 'Categoria')]
        brand_name = optional_string(row, 'Marca')
        product_id = con.execute(text("""
            INSERT INTO produtos(codigo_externo,nome,categoria_id,marca_id)
            VALUES (:codigo,:nome,:categoria,:marca)
            ON CONFLICT(codigo_externo) DO UPDATE
            SET nome=EXCLUDED.nome,categoria_id=EXCLUDED.categoria_id,marca_id=EXCLUDED.marca_id
            RETURNING id
        """), {
            'codigo': external_id,
            'nome': name,
            'categoria': category_id,
            'marca': brand_ids.get(brand_name),
        }).scalar_one()
        product_ids[external_id] = product_id

        sku = string_value(row, 'SKU', external_id.zfill(3))
        current_stock = int(value(row, 'Quantidade_Estoque', value(row, 'Estoque_Atual', 0)))
        initial_stock = int(value(row, 'Estoque_Inicial', current_stock))
        variation_id = con.execute(text("""
            INSERT INTO variacoes_produto(
                produto_id,sku,tamanho,cor,codigo_barras,preco_custo,preco_venda,
                estoque_atual,estoque_minimo,estoque_inicial
            )
            VALUES (:produto,:sku,:tamanho,:cor,:codigo_barras,:custo,:venda,:atual,:minimo,:inicial)
            ON CONFLICT(sku) DO UPDATE SET
                produto_id=EXCLUDED.produto_id,tamanho=EXCLUDED.tamanho,cor=EXCLUDED.cor,
                preco_custo=EXCLUDED.preco_custo,preco_venda=EXCLUDED.preco_venda,
                estoque_minimo=EXCLUDED.estoque_minimo
            RETURNING id
        """), {
            'produto': product_id,
            'sku': sku,
            'tamanho': optional_string(row, 'Tamanho'),
            'cor': optional_string(row, 'Cor'),
            'codigo_barras': optional_string(row, 'Codigo_Barras'),
            'custo': value(row, 'Preco_Custo', 0),
            'venda': value(row, 'Preco_Venda', 0),
            'atual': current_stock,
            'minimo': int(value(row, 'Estoque_Minimo', 0)),
            'inicial': initial_stock,
        }).scalar_one()
        variation_ids[sku] = variation_id

    client_ids = {}
    for _, row in clients.iterrows():
        external_id = string_value(row, 'ID_Cliente')
        document = optional_string(row, 'Documento')
        name = string_value(row, 'Nome')
        if document is not None:
            client_id = con.execute(text("""
                SELECT id FROM clientes WHERE documento=:documento ORDER BY id LIMIT 1
            """), {'documento': document}).scalar_one_or_none()
        else:
            client_id = con.execute(text("""
                SELECT id FROM clientes WHERE nome=:nome ORDER BY id LIMIT 1
            """), {'nome': name}).scalar_one_or_none()
        if client_id is None:
            client_id = con.execute(text("""
                INSERT INTO clientes(nome,documento,telefone,email,cidade,estado,data_cadastro)
                VALUES (:nome,:documento,:telefone,:email,:cidade,:estado,:data_cadastro)
                RETURNING id
            """), {
                'nome': name,
                'documento': document,
                'telefone': optional_string(row, 'Telefone'),
                'email': optional_string(row, 'Email'),
                'cidade': optional_string(row, 'Cidade'),
                'estado': optional_string(row, 'Estado'),
                'data_cadastro': date_value(value(row, 'Data_Cadastro', pd.Timestamp.now())),
            }).scalar_one()
        client_ids[external_id] = client_id

    seller_ids = {}
    for _, row in sellers.iterrows():
        external_id = string_value(row, 'ID_Vendedor')
        name = string_value(row, 'Nome')
        seller_id = con.execute(text("""
            SELECT id FROM vendedores WHERE nome=:nome ORDER BY id LIMIT 1
        """), {'nome': name}).scalar_one_or_none()
        if seller_id is None:
            seller_id = con.execute(text("""
                INSERT INTO vendedores(nome,ativo) VALUES (:nome,:ativo) RETURNING id
            """), {'nome': name, 'ativo': bool(value(row, 'Ativo', True))}).scalar_one()
        seller_ids[external_id] = seller_id

    payment_names = set(sales['Forma_Pagamento'].dropna().astype(str))
    payment_ids = {}
    for name in payment_names:
        payment_ids[name] = con.execute(text("""
            INSERT INTO formas_pagamento(nome) VALUES (:nome)
            ON CONFLICT(nome) DO UPDATE SET nome=EXCLUDED.nome
            RETURNING id
        """), {'nome': name}).scalar_one()

    if not seller_ids:
        seller_ids[''] = con.execute(text("""
            INSERT INTO vendedores(nome) VALUES ('Vendedor Padrão')
            RETURNING id
        """)).scalar_one()

    sales_count = 0
    for sale_code, sale_lines in sales.groupby('ID_Venda', sort=False):
        sale_code = str(sale_code)
        first = sale_lines.iloc[0]
        gross = round(sum(float(value(line, 'Total_Venda', 0)) for _, line in sale_lines.iterrows()), 2)
        total = float(value(first, 'Total_Pedido', gross))
        payment_name = string_value(first, 'Forma_Pagamento')
        client_external_id = string_value(first, 'ID_Cliente')
        seller_external_id = string_value(first, 'ID_Vendedor')
        sale_id = con.execute(text("""
            INSERT INTO vendas(
                codigo_externo,data,cliente_id,vendedor_id,forma_pagamento_id,bruto,liquido
            )
            VALUES (:codigo,:data,:cliente,:vendedor,:pagamento,:bruto,:total)
            ON CONFLICT(codigo_externo) DO UPDATE SET
                data=EXCLUDED.data,cliente_id=EXCLUDED.cliente_id,
                vendedor_id=EXCLUDED.vendedor_id,forma_pagamento_id=EXCLUDED.forma_pagamento_id,
                bruto=EXCLUDED.bruto,liquido=EXCLUDED.liquido
            RETURNING id
        """), {
            'codigo': sale_code,
            'data': date_value(value(first, 'Data', pd.Timestamp.now())),
            'cliente': client_ids.get(client_external_id),
            'vendedor': seller_ids.get(seller_external_id, next(iter(seller_ids.values()))),
            'pagamento': payment_ids[payment_name],
            'bruto': gross,
            'total': total,
        }).scalar_one()

        for line_number, (_, line) in enumerate(sale_lines.iterrows(), start=1):
            sku = string_value(line, 'SKU', string_value(line, 'ID_Produto').zfill(3))
            variation_id = variation_ids[sku]
            quantity = int(value(line, 'Quantidade', 1))
            unit_price = float(value(line, 'Valor_Unitario', 0))
            line_total = float(value(line, 'Total_Venda', unit_price * quantity))
            item_code = string_value(line, 'ID_Item', f'{sale_code}-{sku}-{line_number}')
            con.execute(text("""
                INSERT INTO itens_venda(
                    codigo_externo,venda_id,variacao_id,quantidade,preco_unitario,subtotal
                )
                VALUES (:codigo,:venda,:variacao,:quantidade,:preco,:subtotal)
                ON CONFLICT DO NOTHING
            """), {
                'codigo': item_code,
                'venda': sale_id,
                'variacao': variation_id,
                'quantidade': quantity,
                'preco': unit_price,
                'subtotal': line_total,
            })
        sales_count += 1

    movement_count = 0
    for _, row in movements.iterrows():
        sku = string_value(row, 'SKU', string_value(row, 'ID_Produto').zfill(3))
        con.execute(text("""
            INSERT INTO movimentos_estoque(
                codigo_externo,variacao_id,tipo,quantidade,observacao,criado_em
            )
            VALUES (:codigo,:variacao,:tipo,:quantidade,:observacao,:criado_em)
            ON CONFLICT DO NOTHING
        """), {
            'codigo': string_value(row, 'ID_Movimento'),
            'variacao': variation_ids[sku],
            'tipo': string_value(row, 'Tipo').upper(),
            'quantidade': int(value(row, 'Quantidade', 0)),
            'observacao': string_value(row, 'Observacao'),
            'criado_em': date_value(value(row, 'Data', pd.Timestamp.now())),
        })
        movement_count += 1

print(
    f'Importação concluída: {len(products)} variações, {sales_count} pedidos, '
    f'{sum(len(group) for _, group in sales.groupby("ID_Venda"))} itens e '
    f'{movement_count} movimentos da planilha {source.name}.'
)
