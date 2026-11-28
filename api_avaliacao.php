<?php
require_once 'db.php';
header('Content-Type: application/json');

if (!isset($_SESSION['id_cliente'])) {
    echo json_encode(['ok' => false, 'erro' => 'Faça login para avaliar.']);
    exit;
}

$dados = json_decode(file_get_contents('php://input'), true);
$nota = (int)($dados['nota'] ?? 5);
$comentario = trim($dados['comentario'] ?? '');

if ($nota < 1 || $nota > 5 || $comentario === '') {
    echo json_encode(['ok' => false, 'erro' => 'Preencha nota e comentário.']);
    exit;
}

$stmt = $pdo->prepare("INSERT INTO tb_avaliacoes (id_cliente, nota, comentario) VALUES (?, ?, ?)");
$stmt->execute([$_SESSION['id_cliente'], $nota, $comentario]);
echo json_encode(['ok' => true]);
