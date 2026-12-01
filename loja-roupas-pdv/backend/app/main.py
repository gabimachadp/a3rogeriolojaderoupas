import os
from decimal import Decimal
from typing import Literal, Optional
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql+psycopg://loja:loja123@localhost:5432/loja_roupas')
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
app = FastAPI(title='Moda.Store - Gestão de Estoque', version='1.0.0')
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_credentials=True, allow_methods=['*'], allow_headers=['*'])

def db():
    with Session(engine) as session:
        yield session

class StockMovementCreate(BaseModel):
    variacao_id: int
    tipo: Literal['ENTRADA', 'SAIDA']
    quantidade: int = Field(gt=0)
    observacao: str = Field(min_length=1, max_length=255)

class ProductVariationCreate(BaseModel):
    model_config = ConfigDict(extra='forbid')

    sku: str = Field(min_length=1, max_length=50)
    tamanho: Optional[str] = Field(default=None, max_length=20)
    cor: Optional[str] = Field(default=None, max_length=50)
    codigo_barras: Optional[str] = Field(default=None, max_length=100)
    preco_custo: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    preco_venda: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    estoque_inicial: int = Field(default=0, ge=0)
    estoque_minimo: int = Field(default=0, ge=0)

class ProductCreate(BaseModel):
    model_config = ConfigDict(extra='forbid')

    nome: str = Field(min_length=2, max_length=150)
    codigo_externo: Optional[str] = Field(default=None, max_length=30)
    categoria: Optional[str] = Field(default=None, max_length=100)
    variacoes: list[ProductVariationCreate] = Field(min_length=1)

@app.get('/api/dashboard')
def dashboard(session: Session = Depends(db)):
    estoque = session.execute(text("SELECT COUNT(*) produtos, COALESCE(SUM(estoque_atual),0) unidades FROM variacoes_produto")).mappings().one()
    reposicao = session.execute(text("SELECT COUNT(*) reposicao FROM variacoes_produto WHERE estoque_atual <= estoque_minimo")).scalar_one()
    estoque_critico = session.execute(text("""
        SELECT vp.id,p.nome,vp.sku,vp.tamanho,vp.cor,
               vp.estoque_atual,vp.estoque_minimo,
               GREATEST(vp.estoque_minimo-vp.estoque_atual+1,0) AS unidades_para_repor
        FROM variacoes_produto vp
        JOIN produtos p ON p.id=vp.produto_id
        WHERE vp.estoque_atual<=vp.estoque_minimo
        ORDER BY (vp.estoque_minimo-vp.estoque_atual) DESC,p.nome
        LIMIT 8
    """)).mappings().all()
    return {
        **estoque,
        'reposicao': reposicao,
        'estoque_critico': [dict(row) for row in estoque_critico],
    }

@app.get('/api/products')
def products(q: str = '', session: Session = Depends(db)):
    rows = session.execute(text("""
        SELECT vp.id, p.codigo_externo, p.nome, c.nome categoria, vp.sku, vp.tamanho, vp.cor,
               vp.preco_custo, vp.preco_venda, vp.estoque_atual, vp.estoque_minimo
        FROM variacoes_produto vp
        JOIN produtos p ON p.id=vp.produto_id
        LEFT JOIN categorias c ON c.id=p.categoria_id
        WHERE (:q='' OR p.nome ILIKE '%' || :q || '%' OR vp.sku ILIKE '%' || :q || '%' OR vp.codigo_barras ILIKE '%' || :q || '%')
        ORDER BY p.nome, vp.tamanho, vp.cor
    """), {'q': q}).mappings().all()
    return [dict(r) for r in rows]

@app.post('/api/products', status_code=201)
def create_product(payload: ProductCreate, session: Session = Depends(db)):
    if not payload.nome.strip():
        raise HTTPException(422, 'Informe o nome do produto')
    if any(not variation.sku.strip() for variation in payload.variacoes):
        raise HTTPException(422, 'Informe o SKU de cada variação')

    try:
        category_id = None
        if payload.categoria and payload.categoria.strip():
            category_name = payload.categoria.strip()
            session.execute(text("""
                INSERT INTO categorias(nome) VALUES (:nome)
                ON CONFLICT (nome) DO NOTHING
            """), {'nome': category_name})
            category_id = session.execute(text("""
                SELECT id FROM categorias WHERE nome=:nome
            """), {'nome': category_name}).scalar_one()

        product_id = session.execute(text("""
            INSERT INTO produtos(codigo_externo,nome,categoria_id)
            VALUES (:codigo_externo,:nome,:categoria_id)
            RETURNING id
        """), {
            'codigo_externo': payload.codigo_externo.strip() if payload.codigo_externo else None,
            'nome': payload.nome.strip(),
            'categoria_id': category_id,
        }).scalar_one()

        for variation in payload.variacoes:
            variation_id = session.execute(text("""
                INSERT INTO variacoes_produto(
                    produto_id,sku,tamanho,cor,codigo_barras,preco_custo,preco_venda,
                    estoque_atual,estoque_minimo,estoque_inicial
                )
                VALUES (
                    :produto_id,:sku,:tamanho,:cor,:codigo_barras,:preco_custo,:preco_venda,
                    :estoque_inicial,:estoque_minimo,:estoque_inicial
                )
                RETURNING id
            """), {
                'produto_id': product_id,
                'sku': variation.sku.strip(),
                'tamanho': variation.tamanho.strip() if variation.tamanho else None,
                'cor': variation.cor.strip() if variation.cor else None,
                'codigo_barras': variation.codigo_barras.strip() if variation.codigo_barras else None,
                'preco_custo': variation.preco_custo,
                'preco_venda': variation.preco_venda,
                'estoque_inicial': variation.estoque_inicial,
                'estoque_minimo': variation.estoque_minimo,
            }).scalar_one()

            if variation.estoque_inicial:
                session.execute(text("""
                    INSERT INTO movimentos_estoque(variacao_id,tipo,quantidade,observacao)
                    VALUES (:variacao_id,'ENTRADA',:quantidade,'Estoque inicial no cadastro')
                """), {
                    'variacao_id': variation_id,
                    'quantidade': variation.estoque_inicial,
                })

        session.commit()
        return {'id': product_id, 'variacoes': len(payload.variacoes)}
    except IntegrityError as error:
        session.rollback()
        raise HTTPException(409, 'Código externo ou SKU já cadastrado') from error
    except Exception:
        session.rollback()
        raise

@app.get('/api/inventory/movements')
def inventory_movements(session: Session = Depends(db)):
    rows = session.execute(text("""
        SELECT me.id, me.tipo, me.quantidade, me.observacao, me.criado_em,
               p.nome, vp.sku, vp.tamanho, vp.cor
        FROM movimentos_estoque me
        JOIN variacoes_produto vp ON vp.id=me.variacao_id
        JOIN produtos p ON p.id=vp.produto_id
        ORDER BY me.criado_em DESC, me.id DESC
        LIMIT 50
    """)).mappings().all()
    return [dict(r) for r in rows]

@app.post('/api/inventory/movements')
def create_inventory_movement(payload: StockMovementCreate, session: Session = Depends(db)):
    if not payload.observacao.strip():
        raise HTTPException(422, 'Informe o motivo da movimentação')
    try:
        row = session.execute(text("""
            SELECT estoque_atual FROM variacoes_produto WHERE id=:id FOR UPDATE
        """), {'id': payload.variacao_id}).mappings().first()
        if not row:
            raise HTTPException(404, 'Variação de produto não encontrada')
        if payload.tipo == 'SAIDA' and row['estoque_atual'] < payload.quantidade:
            raise HTTPException(409, 'Estoque insuficiente para essa saída')

        delta = payload.quantidade if payload.tipo == 'ENTRADA' else -payload.quantidade
        estoque_atual = session.execute(text("""
            UPDATE variacoes_produto
            SET estoque_atual=estoque_atual + :delta
            WHERE id=:id
            RETURNING estoque_atual
        """), {'delta': delta, 'id': payload.variacao_id}).scalar_one()
        movement_id = session.execute(text("""
            INSERT INTO movimentos_estoque(variacao_id,tipo,quantidade,observacao)
            VALUES (:variacao_id,:tipo,:quantidade,:observacao)
            RETURNING id
        """), {
            'variacao_id': payload.variacao_id,
            'tipo': payload.tipo,
            'quantidade': payload.quantidade,
            'observacao': payload.observacao.strip(),
        }).scalar_one()
        session.commit()
        return {'id': movement_id, 'estoque_atual': estoque_atual}
    except HTTPException:
        session.rollback()
        raise
    except Exception:
        session.rollback()
        raise

