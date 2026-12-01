ALTER TABLE vendas ADD COLUMN IF NOT EXISTS nome_recebedor VARCHAR(150);
ALTER TABLE vendas ADD COLUMN IF NOT EXISTS email_recebedor VARCHAR(150);
ALTER TABLE vendas ADD COLUMN IF NOT EXISTS telefone_recebedor VARCHAR(30);
ALTER TABLE vendas ADD COLUMN IF NOT EXISTS cep_entrega VARCHAR(8);
ALTER TABLE vendas ADD COLUMN IF NOT EXISTS logradouro_entrega VARCHAR(150);
ALTER TABLE vendas ADD COLUMN IF NOT EXISTS numero_entrega VARCHAR(20);
ALTER TABLE vendas ADD COLUMN IF NOT EXISTS complemento_entrega VARCHAR(100);
ALTER TABLE vendas ADD COLUMN IF NOT EXISTS bairro_entrega VARCHAR(100);
ALTER TABLE vendas ADD COLUMN IF NOT EXISTS cidade_entrega VARCHAR(100);
ALTER TABLE vendas ADD COLUMN IF NOT EXISTS estado_entrega CHAR(2);

DROP VIEW IF EXISTS vw_bi_fato_vendas;

CREATE VIEW vw_bi_fato_vendas AS
SELECT v.data::date AS data, v.id AS id_venda, vp.sku AS id_produto_sku,
       COALESCE(v.cliente_id,0) AS id_cliente, COALESCE(v.vendedor_id,0) AS id_vendedor,
       iv.quantidade, iv.quantidade*iv.preco_unitario AS valor_bruto,
       iv.subtotal AS valor_liquido,
       iv.quantidade*vp.preco_custo AS custo_total,
       iv.subtotal-(iv.quantidade*vp.preco_custo) AS margem_lucro,
       fp.nome AS forma_pagamento,
       v.nome_recebedor, v.email_recebedor, v.telefone_recebedor,
       v.cep_entrega, v.logradouro_entrega, v.numero_entrega,
       v.complemento_entrega, v.bairro_entrega, v.cidade_entrega, v.estado_entrega
FROM itens_venda iv
JOIN vendas v ON v.id=iv.venda_id
JOIN variacoes_produto vp ON vp.id=iv.variacao_id
LEFT JOIN formas_pagamento fp ON fp.id=v.forma_pagamento_id;
