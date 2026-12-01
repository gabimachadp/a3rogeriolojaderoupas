CREATE OR REPLACE VIEW vw_bi_fato_vendas AS
SELECT v.data::date AS data, v.id AS id_venda, vp.sku AS id_produto_sku,
       COALESCE(v.cliente_id,0) AS id_cliente, COALESCE(v.vendedor_id,0) AS id_vendedor,
       iv.quantidade, iv.quantidade*iv.preco_unitario AS valor_bruto,
       iv.subtotal AS valor_liquido,
       iv.quantidade*vp.preco_custo AS custo_total,
       (iv.subtotal-(iv.quantidade*vp.preco_custo)) AS margem_lucro,
       fp.nome AS forma_pagamento,
       v.nome_recebedor, v.email_recebedor, v.telefone_recebedor,
       v.cep_entrega, v.logradouro_entrega, v.numero_entrega,
       v.complemento_entrega, v.bairro_entrega, v.cidade_entrega, v.estado_entrega
FROM itens_venda iv
JOIN vendas v ON v.id=iv.venda_id
JOIN variacoes_produto vp ON vp.id=iv.variacao_id
LEFT JOIN formas_pagamento fp ON fp.id=v.forma_pagamento_id;

CREATE OR REPLACE VIEW vw_bi_dim_produtos AS
SELECT vp.sku, p.nome AS nome_produto, c.nome AS categoria, COALESCE(m.nome,'Sem marca') AS marca,
       vp.tamanho, vp.cor, vp.estoque_atual, vp.estoque_minimo, vp.preco_custo, vp.preco_venda
FROM variacoes_produto vp JOIN produtos p ON p.id=vp.produto_id
LEFT JOIN categorias c ON c.id=p.categoria_id LEFT JOIN marcas m ON m.id=p.marca_id;

CREATE OR REPLACE VIEW vw_bi_dim_clientes AS
SELECT id,nome,COALESCE(cidade,'Não informado') cidade,COALESCE(estado,'') estado,data_cadastro
FROM clientes;

CREATE TABLE IF NOT EXISTS dim_calendario (
  data DATE PRIMARY KEY, ano INTEGER, mes INTEGER, nome_mes VARCHAR(20), dia INTEGER,
  trimestre INTEGER, semana INTEGER, dia_semana VARCHAR(20), fim_semana BOOLEAN
);
INSERT INTO dim_calendario
SELECT d.data, EXTRACT(YEAR FROM d.data)::int, EXTRACT(MONTH FROM d.data)::int,
       TO_CHAR(d.data,'TMMonth'), EXTRACT(DAY FROM d.data)::int,
       EXTRACT(QUARTER FROM d.data)::int, EXTRACT(WEEK FROM d.data)::int,
       TO_CHAR(d.data,'TMDay'), EXTRACT(ISODOW FROM d.data)>=6
FROM generate_series(DATE '2020-01-01', DATE '2030-12-31', INTERVAL '1 day') d(data)
ON CONFLICT(data) DO NOTHING;

CREATE OR REPLACE VIEW vw_bi_dim_calendario AS SELECT * FROM dim_calendario;
CREATE OR REPLACE VIEW vw_bi_dim_vendedores AS SELECT id,nome,ativo FROM vendedores;
CREATE OR REPLACE VIEW vw_bi_dim_pagamentos AS SELECT id,nome FROM formas_pagamento;
