<?php
require_once 'db.php';

if (!isset($_SESSION['id_cliente'])) {
    header("Location: auth.php");
    exit;
}

$id_cliente = $_SESSION['id_cliente'];
$stmt = $pdo->prepare("SELECT * FROM tb_pedidos WHERE id_cliente = ? ORDER BY id_pedido DESC");
$stmt->execute([$id_cliente]);
$pedidos = $stmt->fetchAll();
?>
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>Meus Pedidos &amp; Chat - Delivery</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
<header class="navbar">
    <div class="brand">🍔 Sabor &amp; Delivery</div>
    <nav>
        <a href="index.php">Cardápio</a>
        <a href="meus_pedidos.php" class="active">🛵 Meus Pedidos</a>
        <a href="perfil.php">Meu Perfil</a>
        <span class="user-badge">👤 <?= htmlspecialchars($_SESSION['nome_cliente']) ?></span>
        <a href="auth.php?logout=1" class="btn-sair-nav">Sair</a>
    </nav>
</header>

<main class="container">
    <div class="pedidos-chat-layout">
        <!-- LISTA DE PEDIDOS DO CLIENTE -->
        <section>
            <h2>🛵 Acompanhe seus Pedidos em Tempo Real</h2>
            <?php if (empty($pedidos)): ?>
                <div class="card">
                    <p>Você ainda não fez nenhum pedido. <a href="index.php">Ver cardápio</a>.</p>
                </div>
            <?php else: ?>
                <?php foreach ($pedidos as $ped): ?>
                    <div class="card pedido-item" data-pedido-id="<?= $ped['id_pedido'] ?>">
                        <div class="pedido-topo">
                            <strong>Pedido #<?= $ped['id_pedido'] ?></strong>
                            <span class="status-badge status-<?= strtolower(str_replace(' ', '-', $ped['status'])) ?>"
                                  id="status-pedido-<?= $ped['id_pedido'] ?>">
                                <?= htmlspecialchars($ped['status']) ?>
                            </span>
                        </div>
                        <p class="itens-txt"><?= htmlspecialchars($ped['itens_resumo']) ?></p>
                        <?php if ($ped['observacao']): ?>
                            <small>Obs: <?= htmlspecialchars($ped['observacao']) ?></small>
                        <?php endif; ?>
                        <div class="pedido-rodape">
                            <span>Total: <strong>R$ <?= number_format($ped['total'], 2, ',', '.') ?></strong></span>
                            <button class="btn btn-primary btn-sm"
                                    onclick="abrirChatPedido(<?= $ped['id_pedido'] ?>)">
                                💬 Abrir Mini Chat com a Loja
                            </button>
                        </div>
                    </div>
                <?php endforeach; ?>
            <?php endif; ?>
        </section>

        <!-- MINI CHAT COM O ADMINISTRADOR -->
        <aside class="card chat-box">
            <h3 id="tituloChatCliente">💬 Mini Chat com o Atendimento</h3>
            <p class="chat-sub" id="subChatCliente">Clique em "Abrir Mini Chat" em um pedido para conversar.</p>
            <div id="mensagensChatCliente" class="chat-mensagens"></div>
            <form id="formChatCliente" onsubmit="enviarMensagemCliente(event)" class="chat-form">
                <input type="text" id="inputChatCliente" placeholder="Digite sua mensagem para a loja..." disabled required>
                <button type="submit" id="btnEnviarChatCliente" class="btn btn-primary" disabled>Enviar</button>
            </form>
        </aside>
    </div>
</main>

<script src="app.js"></script>
<script>
    iniciarMonitoramentoPedidos();
    <?php if (!empty($pedidos)): ?>
        abrirChatPedido(<?= (int)$pedidos[0]['id_pedido'] ?>);
    <?php endif; ?>
</script>
</body>
</html>
