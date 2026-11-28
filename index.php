<?php
require_once 'db.php';

$produtos = $pdo->query("SELECT * FROM tb_cardapio WHERE disponivel = 1 ORDER BY id_produto DESC")->fetchAll();
$avaliacoes = $pdo->query("
    SELECT a.*, c.nome
    FROM tb_avaliacoes a
    JOIN tb_clientes c ON a.id_cliente = c.id_cliente
    ORDER BY a.id_avaliacao DESC
")->fetchAll();

$logado = isset($_SESSION['id_cliente']);
?>
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>Cardápio &amp; Pedidos - Delivery</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
<header class="navbar">
    <div class="brand">🍔 Sabor &amp; Delivery</div>
    <nav>
        <a href="index.php" class="active">Cardápio</a>
        <a href="#avaliacoes">Avaliações</a>
        <?php if ($logado): ?>
            <a href="meus_pedidos.php">🛵 Meus Pedidos</a>
            <a href="perfil.php">Meu Perfil</a>
            <span class="user-badge">👤 <?= htmlspecialchars($_SESSION['nome_cliente']) ?></span>
            <a href="auth.php?logout=1" class="btn-sair-nav">Sair</a>
        <?php else: ?>
            <a href="auth.php">Entrar / Criar Conta</a>
        <?php endif; ?>
    </nav>
</header>

<main class="container">
    <div class="layout-loja">
        <!-- COLUNA ESQUERDA: CARDÁPIO -->
        <section class="cardapio-area">
            <div class="filtros-cat">
                <button class="cat-btn active" onclick="filtrarCategoria('Todos', this)">Todos</button>
                <button class="cat-btn" onclick="filtrarCategoria('Lanches', this)">Lanches</button>
                <button class="cat-btn" onclick="filtrarCategoria('Pizzas', this)">Pizzas</button>
                <button class="cat-btn" onclick="filtrarCategoria('Pratos', this)">Pratos</button>
                <button class="cat-btn" onclick="filtrarCategoria('Bebidas', this)">Bebidas</button>
                <button class="cat-btn" onclick="filtrarCategoria('Sobremesas', this)">Sobremesas</button>
            </div>

            <div class="grid-produtos" id="gridProdutos">
                <?php foreach ($produtos as $p): ?>
                    <div class="produto-card" data-categoria="<?= htmlspecialchars($p['categoria']) ?>">
                        <?php if (!empty($p['imagem']) && file_exists($p['imagem'])): ?>
                            <img src="<?= htmlspecialchars($p['imagem']) ?>" alt="<?= htmlspecialchars($p['nome']) ?>">
                        <?php else: ?>
                            <div class="sem-foto">🍽️ Sem foto</div>
                        <?php endif; ?>
                        <div class="produto-info">
                            <span class="badge-cat"><?= htmlspecialchars($p['categoria']) ?></span>
                            <h3><?= htmlspecialchars($p['nome']) ?></h3>
                            <p><?= htmlspecialchars($p['descricao']) ?></p>
                            <div class="produto-footer">
                                <span class="preco">R$ <?= number_format($p['preco'], 2, ',', '.') ?></span>
                                <button class="btn btn-primary btn-sm"
                                        onclick="adicionarCarrinho(<?= $p['id_produto'] ?>, '<?= htmlspecialchars(addslashes($p['nome'])) ?>', <?= $p['preco'] ?>)">
                                    + Pedir
                                </button>
                            </div>
                        </div>
                    </div>
                <?php endforeach; ?>
            </div>
        </section>

        <!-- COLUNA DIREITA: CARRINHO -->
        <aside class="carrinho-card card">
            <h2>🛒 Seu Pedido</h2>
            <div id="listaCarrinho" class="lista-carrinho">
                <p class="vazio">Seu carrinho está vazio.</p>
            </div>
            <label>Observação (opcional):</label>
            <input type="text" id="obsPedido" placeholder="Ex: Sem cebola, troco para 50...">
            <div class="total-box">
                Total: <strong id="totalCarrinho">R$ 0,00</strong>
            </div>
            <?php if ($logado): ?>
                <button class="btn btn-success w-100" onclick="finalizarPedido()">FINALIZAR PEDIDO</button>
            <?php else: ?>
                <a href="auth.php" class="btn btn-primary w-100" style="display:block; text-align:center;">ENTRE PARA PEDIR</a>
            <?php endif; ?>
        </aside>
    </div>

    <!-- SEÇÃO DE AVALIAÇÕES -->
    <section id="avaliacoes" class="avaliacoes-section">
        <h2>⭐ Avaliações e Feedbacks dos Clientes</h2>
        <div class="avaliacoes-grid">
            <div class="card">
                <h3>Deixe sua Avaliação</h3>
                <?php if ($logado): ?>
                    <form id="formAvaliacao" onsubmit="enviarAvaliacao(event)">
                        <label>Sua Nota:</label>
                        <select id="notaAvaliacao" required>
                            <option value="5">⭐⭐⭐⭐⭐ (5 - Excelente)</option>
                            <option value="4">⭐⭐⭐⭐ (4 - Muito Bom)</option>
                            <option value="3">⭐⭐⭐ (3 - Bom)</option>
                            <option value="2">⭐⭐ (2 - Regular)</option>
                            <option value="1">⭐ (1 - Ruim)</option>
                        </select>
                        <label>Comentário / Feedback:</label>
                        <textarea id="comentarioAvaliacao" rows="3" required placeholder="Conte como foi sua experiência..."></textarea>
                        <button type="submit" class="btn btn-primary">PUBLICAR AVALIAÇÃO</button>
                    </form>
                <?php else: ?>
                    <p>Faça <a href="auth.php">login</a> para avaliar nosso atendimento e cardápio.</p>
                <?php endif; ?>
            </div>

            <div class="card">
                <h3>Últimas Opiniões (<?= count($avaliacoes) ?>)</h3>
                <div class="lista-reviews">
                    <?php foreach ($avaliacoes as $av): ?>
                        <div class="review-item">
                            <div class="review-header">
                                <strong><?= htmlspecialchars($av['nome']) ?></strong>
                                <span class="estrelas"><?= str_repeat('★', (int)$av['nota']) ?></span>
                            </div>
                            <p><?= htmlspecialchars($av['comentario']) ?></p>
                            <small><?= date('d/m/Y H:i', strtotime($av['data_avaliacao'])) ?></small>
                        </div>
                    <?php endforeach; ?>
                </div>
            </div>
        </div>
    </section>
</main>

<script src="app.js"></script>
</body>
</html>
