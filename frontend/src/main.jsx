import React, { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import {
  ArrowDownToLine, ArrowUpFromLine, Boxes, Check, CheckCircle2, ChevronRight,
  LayoutDashboard, Plus, Search, Truck, X
} from 'lucide-react'
import './styles.css'

const money = value => Number(value || 0).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })
const emptyVariation = () => ({
  sku: '', tamanho: '', cor: '', codigo_barras: '',
  preco_custo: '0.00', preco_venda: '', estoque_inicial: '0', estoque_minimo: '0'
})
const emptyProduct = () => ({
  nome: '', codigo_externo: '', categoria: '', variacoes: [emptyVariation()]
})

async function request(url, options) {
  const response = await fetch(url, options)
  const data = await response.json().catch(() => ({}))
  if (!response.ok) throw new Error(data.detail || 'Não foi possível concluir a operação')
  return data
}

function App() {
  const [tab, setTab] = useState('dashboard')
  const [products, setProducts] = useState([])
  const [newProduct, setNewProduct] = useState(emptyProduct)
  const [query, setQuery] = useState('')
  const [kpis, setKpis] = useState({})
  const [movements, setMovements] = useState([])
  const [moveForm, setMoveForm] = useState(null)
  const [moveQuantity, setMoveQuantity] = useState('1')
  const [moveNote, setMoveNote] = useState('')
  const [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')

  const refreshProducts = async (search = '') => setProducts(await request(`/api/products?q=${encodeURIComponent(search)}`))
  const refreshDashboard = async () => setKpis(await request('/api/dashboard'))
  const refreshMovements = async () => setMovements(await request('/api/inventory/movements'))

  useEffect(() => {
    Promise.all([
      refreshProducts(),
      refreshDashboard(),
      refreshMovements()
    ]).catch(reason => setError(reason.message))
  }, [])

  useEffect(() => {
    const timer = setTimeout(() => refreshProducts(query).catch(reason => setError(reason.message)), 200)
    return () => clearTimeout(timer)
  }, [query])

  const title = {
    dashboard: 'Painel administrativo',
    products: 'Estoque',
    newProduct: 'Novo produto'
  }[tab]

  const updateProductField = (field, value) => {
    setNewProduct(current => ({ ...current, [field]: value }))
  }

  const updateVariationField = (index, field, value) => {
    setNewProduct(current => ({
      ...current,
      variacoes: current.variacoes.map((variation, row) =>
        row === index ? { ...variation, [field]: value } : variation
      )
    }))
  }

  const submitProduct = async event => {
    event.preventDefault()
    setBusy(true)
    setError('')
    setNotice('')
    try {
      const result = await request('/api/products', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          nome: newProduct.nome.trim(),
          codigo_externo: newProduct.codigo_externo.trim() || null,
          categoria: newProduct.categoria.trim() || null,
          variacoes: newProduct.variacoes.map(variation => ({
            sku: variation.sku.trim(),
            tamanho: variation.tamanho.trim() || null,
            cor: variation.cor.trim() || null,
            codigo_barras: variation.codigo_barras.trim() || null,
            preco_custo: variation.preco_custo,
            preco_venda: variation.preco_venda,
            estoque_inicial: Number(variation.estoque_inicial),
            estoque_minimo: Number(variation.estoque_minimo)
          }))
        })
      })
      setNewProduct(emptyProduct())
      setQuery('')
      setTab('products')
      setNotice(`Produto cadastrado com ${result.variacoes} variação(ões).`)
      await Promise.all([refreshProducts(''), refreshDashboard(), refreshMovements()])
    } catch (reason) {
      setError(reason.message)
    } finally {
      setBusy(false)
    }
  }

  const submitMovement = async event => {
    event.preventDefault()
    setBusy(true)
    setError('')
    setNotice('')
    try {
      await request('/api/inventory/movements', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          variacao_id: moveForm.product.id,
          tipo: moveForm.type,
          quantidade: Number(moveQuantity),
          observacao: moveNote.trim()
        })
      })
      setNotice(`Movimento de ${moveForm.type === 'ENTRADA' ? 'entrada' : 'saída'} registrado.`)
      setMoveForm(null)
      setMoveNote('')
      setMoveQuantity('1')
      await Promise.all([refreshProducts(query), refreshDashboard(), refreshMovements()])
    } catch (reason) {
      setError(reason.message)
    } finally {
      setBusy(false)
    }
  }

  return <div className="app-shell">
    <aside className="sidebar">
      <a className="brand" href="#" onClick={event => { event.preventDefault(); setTab('dashboard') }}><span className="brand-mark">M</span><span>MODA<span className="brand-light">.STORE</span></span></a>
      <span className="nav-caption">ADMINISTRAÇÃO</span>
      <nav>
        <button className={tab === 'dashboard' ? 'active' : ''} onClick={() => setTab('dashboard')}><LayoutDashboard size={18}/>Painel administrativo</button>
        <button className={tab === 'products' ? 'active' : ''} onClick={() => setTab('products')}><Boxes size={18}/>Estoque</button>
        <button className={tab === 'newProduct' ? 'active' : ''} onClick={() => setTab('newProduct')}><Plus size={18}/>Novo produto</button>
      </nav>
      <div className="sidebar-bottom"><span className="online-dot"/>Controle de estoque</div>
    </aside>

    <main className="main-area">
      <header className="topbar">
        <div><span className="eyebrow">MODA.STORE / ADMINISTRAÇÃO</span><h1>{title}</h1></div>
        <button className="top-action" onClick={() => setTab('products')} disabled={tab === 'products'}><Boxes size={18}/><span>Gerenciar estoque</span></button>
      </header>
      <div className="message-area">
        {error && <div className="message error-message" role="alert">{error}<button onClick={() => setError('')} aria-label="Fechar"><X size={15}/></button></div>}
        {notice && <div className="message success-message" role="status">{notice}<button onClick={() => setNotice('')} aria-label="Fechar"><X size={15}/></button></div>}
      </div>

      {tab === 'products' && <section className="inventory-content">
        <div className="section-heading"><div><span className="eyebrow">CONTROLE DE PRODUTOS</span><h2>Estoque e movimentações</h2></div><button className="add-product-button" onClick={() => { setError(''); setNotice(''); setTab('newProduct') }}><Plus size={16}/> Novo produto</button></div>
        <div className="inventory-stats"><article><span>Unidades em estoque</span><b>{kpis.unidades || 0}</b></article><article><span>Variações cadastradas</span><b>{kpis.produtos || products.length}</b></article><article><span>Precisam reposição</span><b className={Number(kpis.reposicao) > 0 ? 'warning-text' : ''}>{kpis.reposicao || 0}</b></article></div>
        <div className="inventory-panel"><div className="panel-title"><div><h3>Produtos</h3><span>Registre recebimentos e baixas manuais</span></div><div className="search-box compact-search"><Search size={16}/><input value={query} onChange={event => setQuery(event.target.value)} placeholder="Buscar produto"/></div></div>
          <div className="table-scroll"><table><thead><tr><th>Produto / SKU</th><th>Variação</th><th>Preço</th><th>Disponível</th><th>Ações</th></tr></thead><tbody>
            {products.map(product => <tr key={product.id}><td><b>{product.nome}</b><small>{product.sku}</small></td><td>{product.tamanho || 'Único'} · {product.cor || 'Sem cor'}</td><td>{money(product.preco_venda)}</td><td><span className={Number(product.estoque_atual) <= Number(product.estoque_minimo) ? 'inventory-low' : 'inventory-ok'}>{product.estoque_atual} un.</span></td><td><div className="movement-actions"><button onClick={() => { setMoveForm({ product, type: 'ENTRADA' }); setMoveQuantity('1'); setMoveNote('') }}><ArrowDownToLine size={15}/> Entrada</button><button className="out-action" disabled={Number(product.estoque_atual) < 1} onClick={() => { setMoveForm({ product, type: 'SAIDA' }); setMoveQuantity('1'); setMoveNote('') }}><ArrowUpFromLine size={15}/> Saída</button></div></td></tr>)}
            {!products.length && <tr><td colSpan="5" className="table-empty">Nenhum produto encontrado.</td></tr>}
          </tbody></table></div>
        </div>
        <div className="inventory-panel movement-panel"><div className="panel-title"><div><h3>Movimentações recentes</h3><span>Últimos 50 registros de estoque</span></div></div>
          <div className="table-scroll"><table><thead><tr><th>Data</th><th>Produto</th><th>Movimento</th><th>Quantidade</th><th>Observação</th></tr></thead><tbody>
            {movements.map(move => <tr key={move.id}><td>{new Date(move.criado_em).toLocaleString('pt-BR')}</td><td><b>{move.nome}</b><small>{move.sku} · {move.tamanho || 'Único'} · {move.cor || 'Sem cor'}</small></td><td><span className={`movement-badge ${move.tipo === 'ENTRADA' ? 'entry' : 'exit'}`}>{move.tipo}</span></td><td>{move.quantidade}</td><td>{move.observacao}</td></tr>)}
            {!movements.length && <tr><td colSpan="5" className="table-empty">Ainda não há movimentações.</td></tr>}
          </tbody></table></div>
        </div>
      </section>}

      {tab === 'newProduct' && <section className="inventory-content product-create-page">
        <div className="section-heading"><div><span className="eyebrow">CADASTRO DE ESTOQUE</span><h2>Novo produto</h2><p className="product-create-description">Cadastre os dados do produto e uma ou mais variações de tamanho/cor.</p></div></div>
        <form className="product-create-form" onSubmit={submitProduct}>
          <div className="inventory-panel">
            <div className="panel-title"><div><h3>Dados do produto</h3><span>Informações gerais compartilhadas entre as variações</span></div></div>
            <div className="product-form-grid">
              <label className="form-field">Nome do produto<input required minLength="2" maxLength="150" value={newProduct.nome} onChange={event => updateProductField('nome', event.target.value)} placeholder="Ex.: Camiseta básica"/></label>
              <label className="form-field">Categoria<input maxLength="100" value={newProduct.categoria} onChange={event => updateProductField('categoria', event.target.value)} placeholder="Ex.: Camisetas"/></label>
              <label className="form-field">Código externo <span className="optional-label">opcional</span><input maxLength="30" value={newProduct.codigo_externo} onChange={event => updateProductField('codigo_externo', event.target.value)} placeholder="Código de referência"/></label>
            </div>
          </div>
          {newProduct.variacoes.map((variation, index) => <div className="inventory-panel product-variation-panel" key={index}>
            <div className="panel-title"><div><h3>Variação {index + 1}</h3><span>SKU, tamanho/cor, preço e estoque</span></div>{newProduct.variacoes.length > 1 && <button className="remove-variation-button" type="button" onClick={() => setNewProduct(current => ({ ...current, variacoes: current.variacoes.filter((_, row) => row !== index) }))} aria-label={`Remover variação ${index + 1}`}><X size={17}/></button>}</div>
            <div className="product-form-grid">
              <label className="form-field">SKU<input required maxLength="50" value={variation.sku} onChange={event => updateVariationField(index, 'sku', event.target.value)} placeholder="Ex.: CAM-001-P"/></label>
              <label className="form-field">Código de barras <span className="optional-label">opcional</span><input maxLength="100" value={variation.codigo_barras} onChange={event => updateVariationField(index, 'codigo_barras', event.target.value)} placeholder="Código de barras"/></label>
              <label className="form-field">Tamanho <span className="optional-label">opcional</span><input maxLength="20" value={variation.tamanho} onChange={event => updateVariationField(index, 'tamanho', event.target.value)} placeholder="Ex.: P, M ou 38"/></label>
              <label className="form-field">Cor <span className="optional-label">opcional</span><input maxLength="50" value={variation.cor} onChange={event => updateVariationField(index, 'cor', event.target.value)} placeholder="Ex.: Preto"/></label>
              <label className="form-field">Preço de custo<input type="number" min="0" step="0.01" required value={variation.preco_custo} onChange={event => updateVariationField(index, 'preco_custo', event.target.value)}/></label>
              <label className="form-field">Preço de venda<input type="number" min="0.01" step="0.01" required value={variation.preco_venda} onChange={event => updateVariationField(index, 'preco_venda', event.target.value)}/></label>
              <label className="form-field">Estoque inicial<input type="number" min="0" step="1" required value={variation.estoque_inicial} onChange={event => updateVariationField(index, 'estoque_inicial', event.target.value)}/></label>
              <label className="form-field">Estoque mínimo<input type="number" min="0" step="1" required value={variation.estoque_minimo} onChange={event => updateVariationField(index, 'estoque_minimo', event.target.value)}/></label>
            </div>
          </div>)}
          <button className="add-variation-button" type="button" onClick={() => setNewProduct(current => ({ ...current, variacoes: [...current.variacoes, emptyVariation()] }))}><Plus size={16}/> Adicionar variação</button>
          <div className="product-form-actions"><button className="cancel-product-button" type="button" onClick={() => setTab('products')}>Cancelar</button><button className="primary-button" disabled={busy}>{busy ? 'Salvando produto…' : 'Cadastrar produto'}</button></div>
        </form>
      </section>}

      {tab === 'dashboard' && <section className="dashboard-content">
        <div className="manager-welcome"><div><span className="eyebrow">CONTROLE DE ESTOQUE</span><h2>Visão geral</h2><p>Acompanhe os saldos, reposições e movimentações da loja.</p></div><button onClick={() => setTab('products')}><Boxes size={17}/> Gerenciar estoque</button></div>
        <div className="dashboard-kpis">
          <article><span>Unidades em estoque</span><b>{kpis.unidades || 0}</b><small>Saldo atual de todas as variações</small></article>
          <article><span>Variações cadastradas</span><b>{kpis.produtos || 0}</b><small>Tamanhos e cores disponíveis</small></article>
          <article className={Number(kpis.reposicao) > 0 ? 'kpi-alert' : ''}><span>Precisam reposição</span><b>{kpis.reposicao || 0}</b><small>Variações no limite ou abaixo</small></article>
        </div>
        <div className="assistant-banner"><div className="assistant-mark"><Check size={19}/></div><div><b>Situação do estoque</b><p>{Number(kpis.reposicao) > 0 ? `${kpis.reposicao} variações estão no estoque mínimo ou abaixo dele. Revise os saldos e registre entradas para reposição.` : 'Nenhuma variação precisa de reposição no momento. Consulte as movimentações para acompanhar entradas e saídas.'}</p></div><button onClick={() => setTab('products')}>Ver estoque <ChevronRight size={16}/></button></div>
        <div className="dashboard-grid">
          <section className="manager-card"><div className="manager-card-title"><div><h3>Reposição prioritária</h3><span>Produtos no limite definido para o estoque</span></div><button className="text-action" onClick={() => setTab('products')}>Ver todos <ChevronRight size={14}/></button></div>
            <div className="priority-list">{(kpis.estoque_critico || []).map(product => <div className="priority-row" key={product.id}><span className="priority-dot"/><div><b>{product.nome}</b><small>{product.sku} · {product.tamanho || 'Único'} · {product.cor || 'Sem cor'}</small></div><span className="priority-stock">{product.estoque_atual}/{product.estoque_minimo}</span><button aria-label={`Registrar entrada de ${product.nome}`} onClick={() => { setMoveForm({ product, type: 'ENTRADA' }); setMoveQuantity('1'); setMoveNote('') }}><ArrowDownToLine size={15}/></button></div>)}
              {!kpis.estoque_critico?.length && <div className="manager-empty"><CheckCircle2 size={20}/><span>Estoque acima do mínimo em todos os produtos.</span></div>}
            </div>
          </section>
          <section className="manager-card dashboard-movements-card"><div className="manager-card-title"><div><h3>Movimentações recentes</h3><span>Últimas entradas e saídas registradas</span></div><button className="text-action" onClick={() => setTab('products')}>Ver estoque <ChevronRight size={14}/></button></div>
            <div className="dashboard-movements">{movements.slice(0, 6).map(move => <div className="dashboard-movement-row" key={move.id}><div><b>{move.nome}</b><small>{move.sku} · {move.tamanho || 'Único'} · {move.cor || 'Sem cor'} · {new Date(move.criado_em).toLocaleString('pt-BR')}</small></div><span className={`movement-badge ${move.tipo === 'ENTRADA' ? 'entry' : 'exit'}`}>{move.tipo}</span><b className={move.tipo === 'ENTRADA' ? 'inventory-ok' : ''}>{move.tipo === 'ENTRADA' ? '+' : '-'}{move.quantidade} un.</b></div>)}
              {!movements.length && <div className="manager-empty">Ainda não há movimentações de estoque.</div>}
            </div>
          </section>
        </div>
      </section>}
    </main>

    {moveForm && <div className="modal-backdrop" onMouseDown={event => { if (event.target === event.currentTarget && !busy) setMoveForm(null) }}>
      <form className="movement-modal" onSubmit={submitMovement}>
        <button type="button" className="modal-close" aria-label="Fechar" onClick={() => setMoveForm(null)}><X size={18}/></button>
        <span className={`modal-icon ${moveForm.type === 'ENTRADA' ? 'modal-entry' : 'modal-exit'}`}>{moveForm.type === 'ENTRADA' ? <ArrowDownToLine size={20}/> : <ArrowUpFromLine size={20}/>}</span>
        <span className="eyebrow">ATUALIZAÇÃO DE ESTOQUE</span><h2>Registrar {moveForm.type === 'ENTRADA' ? 'entrada' : 'saída'}</h2>
        <p className="modal-product">{moveForm.product.nome} · {moveForm.product.tamanho || 'Único'} · {moveForm.product.cor || 'Sem cor'}<br/><b>Estoque atual: {moveForm.product.estoque_atual} un.</b></p>
        <label className="field-label">Quantidade<input type="number" min="1" max={moveForm.type === 'SAIDA' ? moveForm.product.estoque_atual : undefined} required value={moveQuantity} onChange={event => setMoveQuantity(event.target.value)}/></label>
        <label className="field-label">Motivo / observação<input type="text" required maxLength="255" value={moveNote} onChange={event => setMoveNote(event.target.value)} placeholder={moveForm.type === 'ENTRADA' ? 'Ex.: Recebimento do fornecedor' : 'Ex.: Avaria, ajuste ou devolução'}/></label>
        <button className="primary-button" disabled={busy || Number(moveQuantity) < 1 || !moveNote.trim()}>{busy ? 'Salvando…' : 'Confirmar movimentação'}</button>
      </form>
    </div>}
  </div>
}

createRoot(document.getElementById('root')).render(<App/>)
