<?php
require_once 'db.php';
header('Content-Type: application/json');

if (!isset($_SESSION['id_cliente'])) {
    echo json_encode(['ok' => false, 'erro' => 'Não autenticado']);
    exit;
}

$id_cliente = $_SESSION['id_cliente'];

if ($_SERVER['REQUEST_METHOD'] === 'GET') {
    $id_pedido = (int)($_GET['id_pedido'] ?? 0);
    $check = $pdo->prepare("SELECT id_pedido FROM tb_pedidos WHERE id_pedido = ? AND id_cliente = ?");
    $check->execute([$id_pedido, $id_cliente]);
    if (!$check->fetch()) {
        echo json_encode(['ok' => false]);
        exit;
    }

    $stmt = $pdo->prepare("SELECT remetente, mensagem, DATE_FORMAT(data_envio, '%H:%i') AS hora FROM tb_chat WHERE id_pedido = ? ORDER BY id_mensagem ASC");
    $stmt->execute([$id_pedido]);
    echo json_encode(['ok' => true, 'mensagens' => $stmt->fetchAll()]);
    exit;
}

$dados = json_decode(file_get_contents('php://input'), true);
$id_pedido = (int)($dados['id_pedido'] ?? 0);
$mensagem = trim($dados['mensagem'] ?? '');

if ($id_pedido && $mensagem !== '') {
    $check = $pdo->prepare("SELECT id_pedido FROM tb_pedidos WHERE id_pedido = ? AND id_cliente = ?");
    $check->execute([$id_pedido, $id_cliente]);
    if ($check->fetch()) {
        $ins = $pdo->prepare("INSERT INTO tb_chat (id_pedido, remetente, mensagem) VALUES (?, 'cliente', ?)");
        $ins->execute([$id_pedido, $mensagem]);
        echo json_encode(['ok' => true]);
        exit;
    }
}
echo json_encode(['ok' => false]);
