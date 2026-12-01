ALTER TABLE itens_venda
  ADD COLUMN IF NOT EXISTS codigo_externo VARCHAR(80);

CREATE UNIQUE INDEX IF NOT EXISTS ix_itens_venda_codigo_externo
  ON itens_venda(codigo_externo)
  WHERE codigo_externo IS NOT NULL;

ALTER TABLE movimentos_estoque
  ADD COLUMN IF NOT EXISTS codigo_externo VARCHAR(100);

CREATE UNIQUE INDEX IF NOT EXISTS ix_movimentos_estoque_codigo_externo
  ON movimentos_estoque(codigo_externo)
  WHERE codigo_externo IS NOT NULL;

DROP VIEW IF EXISTS vw_bi_fato_vendas;

CREATE VIEW vw_bi_fato_vendas AS
SELECT v.data::date AS data, v.id AS id_venda, vp.sku AS id_produto_sku,
       COALESCE(v.cliente_id,0) AS id_cliente, COALESCE(v.vendedor_id,0) AS id_vendedor,
       iv.quantidade, iv.quantidade*iv.preco_unitario AS valor_bruto,
       iv.subtotal AS valor_liquido,
       iv.quantidade*vp.preco_custo AS custo_total,
       iv.subtotal-(iv.quantidade*vp.preco_custo) AS margem_lucro,
       fp.nome AS forma_pagamento
FROM itens_venda iv
JOIN vendas v ON v.id=iv.venda_id
JOIN variacoes_produto vp ON vp.id=iv.variacao_id
LEFT JOIN formas_pagamento fp ON fp.id=v.forma_pagamento_id;

ALTER TABLE vendas DROP COLUMN IF EXISTS desconto;
ALTER TABLE itens_venda DROP COLUMN IF EXISTS desconto;
