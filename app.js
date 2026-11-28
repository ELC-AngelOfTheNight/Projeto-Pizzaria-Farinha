let carrinho = [];
let pedidoChatAtivo = null;

function filtrarCategoria(categoria, btn) {
    document.querySelectorAll('.cat-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');

    document.querySelectorAll('.produto-card').forEach(card => {
        if (categoria === 'Todos' || card.dataset.categoria === categoria) {
            card.style.display = 'flex';
        } else {
            card.style.display = 'none';
        }
    });
}

function adicionarCarrinho(id, nome, preco) {
    const existente = carrinho.find(item => item.id === id);
    if (existente) {
        existente.qtd++;
    } else {
        carrinho.push({ id, nome, preco: parseFloat(preco), qtd: 1 });
    }
    renderizarCarrinho();
}

function alterarQtd(id, delta) {
    const idx = carrinho.findIndex(item => item.id === id);
    if (idx > -1) {
        carrinho[idx].qtd += delta;
        if (carrinho[idx].qtd <= 0) carrinho.splice(idx, 1);
    }
    renderizarCarrinho();
}

function renderizarCarrinho() {
    const lista = document.getElementById('listaCarrinho');
    const totalEl = document.getElementById('totalCarrinho');
    if (!lista) return;

    if (carrinho.length === 0) {
        lista.innerHTML = '<p class="vazio">Seu carrinho está vazio.</p>';
        totalEl.textContent = 'R$ 0,00';
        return;
    }

    let total = 0;
    lista.innerHTML = carrinho.map(item => {
        total += item.preco * item.qtd;
        return `
            <div class="item-carrinho">
                <div>
                    <strong>${item.nome}</strong><br>
                    <small>R$ ${(item.preco * item.qtd).toFixed(2).replace('.', ',')}</small>
                </div>
                <div class="qtd-btns">
                    <button onclick="alterarQtd(${item.id}, -1)">-</button>
                    <span> ${item.qtd} </span>
                    <button onclick="alterarQtd(${item.id}, 1)">+</button>
                </div>
            </div>
        `;
    }).join('');

    totalEl.textContent = `R$ ${total.toFixed(2).replace('.', ',')}`;
}

async function finalizarPedido() {
    if (carrinho.length === 0) {
        alert('Adicione itens ao carrinho antes de finalizar!');
        return;
    }
    const observacao = document.getElementById('obsPedido').value;
    const resp = await fetch('api_pedido.php', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ itens: carrinho, observacao })
    });
    const dados = await resp.json();
    if (dados.ok) {
        alert(`Pedido #${dados.id_pedido} realizado com sucesso!`);
        window.location.href = 'meus_pedidos.php';
    } else {
        alert(dados.erro || 'Erro ao finalizar pedido.');
    }
}

async function enviarAvaliacao(e) {
    e.preventDefault();
    const nota = document.getElementById('notaAvaliacao').value;
    const comentario = document.getElementById('comentarioAvaliacao').value;

    const resp = await fetch('api_avaliacao.php', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ nota, comentario })
    });
    const dados = await resp.json();
    if (dados.ok) {
        alert('Obrigado pela sua avaliação!');
        window.location.reload();
    } else {
        alert(dados.erro || 'Erro ao enviar avaliação.');
    }
}

function abrirChatPedido(idPedido) {
    pedidoChatAtivo = idPedido;
    document.getElementById('tituloChatCliente').textContent = `💬 Mini Chat - Pedido #${idPedido}`;
    document.getElementById('subChatCliente').textContent = 'Conversando diretamente com a cozinha/atendimento';
    document.getElementById('inputChatCliente').disabled = false;
    document.getElementById('btnEnviarChatCliente').disabled = false;
    carregarMensagensCliente();
}

async function carregarMensagensCliente() {
    if (!pedidoChatAtivo) return;
    const resp = await fetch(`api_chat.php?id_pedido=${pedidoChatAtivo}`);
    const dados = await resp.json();
    if (!dados.ok) return;

    const box = document.getElementById('mensagensChatCliente');
    box.innerHTML = dados.mensagens.map(m => {
        const classe = m.remetente === 'cliente' ? 'msg-cliente' : 'msg-adm';
        const autor = m.remetente === 'cliente' ? 'Você' : 'Loja (ADM)';
        return `
            <div class="msg-bolha ${classe}">
                <strong>${autor} (${m.hora}):</strong><br>${m.mensagem}
            </div>
        `;
    }).join('');
    box.scrollTop = box.scrollHeight;
}

async function enviarMensagemCliente(e) {
    e.preventDefault();
    if (!pedidoChatAtivo) return;
    const input = document.getElementById('inputChatCliente');
    const mensagem = input.value.trim();
    if (!mensagem) return;

    await fetch('api_chat.php', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id_pedido: pedidoChatAtivo, mensagem })
    });
    input.value = '';
    carregarMensagensCliente();
}

function iniciarMonitoramentoPedidos() {
    setInterval(async () => {
        if (pedidoChatAtivo) {
            carregarMensagensCliente();
        }
        const resp = await fetch('api_pedido.php?acao=status');
        const dados = await resp.json();
        if (dados.ok) {
            dados.pedidos.forEach(p => {
                const badge = document.getElementById(`status-pedido-${p.id_pedido}`);
                if (badge && badge.textContent.trim() !== p.status) {
                    badge.textContent = p.status;
                    badge.className = 'status-badge status-' + p.status.toLowerCase().replace(' ', '-');
                }
            });
        }
    }, 3000);
}
