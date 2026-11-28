<?php
require_once 'db.php';

if (!isset($_SESSION['id_cliente'])) {
    header("Location: auth.php");
    exit;
}

$id_cliente = $_SESSION['id_cliente'];
$mensagem = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $nome = trim($_POST['nome'] ?? '');
    $email = trim($_POST['email'] ?? '');
    $telefone = trim($_POST['telefone'] ?? '');
    $endereco = trim($_POST['endereco'] ?? '');
    $senha = trim($_POST['senha'] ?? '');

    if ($nome && $email && $senha) {
        $stmt = $pdo->prepare("UPDATE tb_clientes SET nome = ?, email = ?, telefone = ?, endereco = ?, senha = ? WHERE id_cliente = ?");
        $stmt->execute([$nome, $email, $telefone, $endereco, $senha, $id_cliente]);
        $_SESSION['nome_cliente'] = $nome;
        $mensagem = "Dados atualizados com sucesso!";
    }
}

$stmt = $pdo->prepare("SELECT * FROM tb_clientes WHERE id_cliente = ?");
$stmt->execute([$id_cliente]);
$cliente = $stmt->fetch();
?>
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>Meu Perfil - Delivery</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
<header class="navbar">
    <div class="brand">🍔 Sabor &amp; Delivery</div>
    <nav>
        <a href="index.php">Cardápio</a>
        <a href="meus_pedidos.php">🛵 Meus Pedidos</a>
        <a href="perfil.php" class="active">Meu Perfil</a>
        <span class="user-badge">👤 <?= htmlspecialchars($_SESSION['nome_cliente']) ?></span>
        <a href="auth.php?logout=1" class="btn-sair-nav">Sair</a>
    </nav>
</header>

<main class="container" style="max-width: 600px;">
    <?php if ($mensagem): ?>
        <div class="alert alert-success"><?= htmlspecialchars($mensagem) ?></div>
    <?php endif; ?>

    <div class="card">
        <h2>👤 Meus Dados &amp; Endereço de Entrega</h2>
        <form method="POST">
            <label>Nome Completo</label>
            <input type="text" name="nome" required value="<?= htmlspecialchars($cliente['nome']) ?>">

            <label>E-mail</label>
            <input type="email" name="email" required value="<?= htmlspecialchars($cliente['email']) ?>">

            <label>Telefone / WhatsApp</label>
            <input type="text" name="telefone" value="<?= htmlspecialchars($cliente['telefone']) ?>">

            <label>Endereço Completo para Entrega</label>
            <input type="text" name="endereco" required value="<?= htmlspecialchars($cliente['endereco']) ?>">

            <label>Senha</label>
            <input type="text" name="senha" required value="<?= htmlspecialchars($cliente['senha']) ?>">

            <button type="submit" class="btn btn-primary w-100">SALVAR ALTERAÇÕES</button>
        </form>
    </div>
</main>
</body>
</html>
