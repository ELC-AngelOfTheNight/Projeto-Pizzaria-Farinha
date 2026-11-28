<?php
require_once 'db.php';
header('Content-Type: application/json');

if (!isset($_SESSION['id_cliente'])) {
    echo json_encode(['ok' => false, 'erro' => 'Faça login para continuar.']);
    exit;
}

$id_cliente = $_SESSION['id_cliente'];
$acao = $_GET['acao'] ?? 'criar';

if ($acao === 'status') {
    $stmt = $pdo->prepare("SELECT id_pedido, status FROM tb_pedidos WHERE id_cliente = ?");
    $stmt->execute([$id_cliente]);
    echo json_encode(['ok' => true, 'pedidos' => $stmt->fetchAll()]);
    exit;
}

$dados = json_decode(file_get_contents('php://input'), true);
$itens = $dados['itens'] ?? [];
$observacao = trim($dados['observacao'] ?? '');

if (empty($itens)) {
    echo json_encode(['ok' => false, 'erro' => 'Carrinho vazio.']);
    exit;
}

$total = 0;
$resumo_partes = [];
foreach ($itens as $item) {
    $subtotal = $item['preco'] * $item['qtd'];
    $total += $subtotal;
    $resumo_partes[] = "{$item['qtd']}x {$item['nome']}";
}
$itens_resumo = implode(', ', $resumo_partes);

$pdo->beginTransaction();
try {
    $stmt = $pdo->prepare("INSERT INTO tb_pedidos (id_cliente, itens_resumo, total, status, observacao) VALUES (?, ?, ?, 'Na cozinha', ?)");
    $stmt->execute([$id_cliente, $itens_resumo, $total, $observacao]);
    $id_pedido = $pdo->lastInsertId();

    $stmtItem = $pdo->prepare("INSERT INTO tb_pedido_itens (id_pedido, id_produto, quantidade, preco_unitario) VALUES (?, ?, ?, ?)");
    foreach ($itens as $item) {
        $stmtItem->execute([$id_pedido, $item['id'], $item['qtd'], $item['preco']]);
    }

    $stmtMsg = $pdo->prepare("INSERT INTO tb_chat (id_pedido, remetente, mensagem) VALUES (?, 'adm', 'Pedido recebido! Já enviamos para a cozinha.')");
    $stmtMsg->execute([$id_pedido]);

    $pdo->commit();
    echo json_encode(['ok' => true, 'id_pedido' => $id_pedido]);
} catch (Exception $e) {
    $pdo->rollBack();
    echo json_encode(['ok' => false, 'erro' => $e->getMessage()]);
}
