<?php
require_once 'db.php';

if (isset($_GET['logout'])) {
    session_destroy();
    header("Location: index.php");
    exit;
}

$erro = '';
$sucesso = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $acao = $_POST['acao'] ?? '';

    if ($acao === 'login') {
        $email = trim($_POST['email'] ?? '');
        $senha = trim($_POST['senha'] ?? '');

        $stmt = $pdo->prepare("SELECT * FROM tb_clientes WHERE email = ? AND senha = ?");
        $stmt->execute([$email, $senha]);
        $cliente = $stmt->fetch();

        if ($cliente) {
            $_SESSION['id_cliente'] = $cliente['id_cliente'];
            $_SESSION['nome_cliente'] = $cliente['nome'];
            header("Location: index.php");
            exit;
        } else {
            $erro = "E-mail ou senha incorretos!";
        }
    } elseif ($acao === 'cadastro') {
        $nome = trim($_POST['nome'] ?? '');
        $email = trim($_POST['email'] ?? '');
        $senha = trim($_POST['senha'] ?? '');
        $telefone = trim($_POST['telefone'] ?? '');
        $endereco = trim($_POST['endereco'] ?? '');

        if (!$nome || !$email || !$senha) {
            $erro = "Preencha nome, e-mail e senha!";
        } else {
            $check = $pdo->prepare("SELECT id_cliente FROM tb_clientes WHERE email = ?");
            $check->execute([$email]);
            if ($check->fetch()) {
                $erro = "Este e-mail já está cadastrado!";
            } else {
                $ins = $pdo->prepare("INSERT INTO tb_clientes (nome, email, senha, telefone, endereco) VALUES (?, ?, ?, ?, ?)");
                $ins->execute([$nome, $email, $senha, $telefone, $endereco]);
                $sucesso = "Conta criada com sucesso! Faça login ao lado.";
            }
        }
    }
}
?>
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>Acesso do Cliente - Delivery</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
<header class="navbar">
    <div class="brand">🍔 Sabor &amp; Delivery</div>
    <nav>
        <a href="index.php">Cardápio</a>
        <a href="auth.php" class="active">Entrar / Cadastrar</a>
    </nav>
</header>

<main class="container">
    <?php if ($erro): ?>
        <div class="alert alert-error"><?= htmlspecialchars($erro) ?></div>
    <?php endif; ?>
    <?php if ($sucesso): ?>
        <div class="alert alert-success"><?= htmlspecialchars($sucesso) ?></div>
    <?php endif; ?>

    <div class="auth-grid">
        <div class="card">
            <h2>Já tenho conta (Login)</h2>
            <form method="POST">
                <input type="hidden" name="acao" value="login">
                <label>E-mail</label>
                <input type="email" name="email" required placeholder="seu@email.com">
                <label>Senha</label>
                <input type="password" name="senha" required placeholder="Sua senha">
                <button type="submit" class="btn btn-primary">ENTRAR</button>
            </form>
        </div>

        <div class="card">
            <h2>Criar Nova Conta</h2>
            <form method="POST">
                <input type="hidden" name="acao" value="cadastro">
                <label>Nome Completo</label>
                <input type="text" name="nome" required placeholder="Ex: Maria Souza">
                <label>E-mail</label>
                <input type="email" name="email" required placeholder="maria@email.com">
                <label>Senha</label>
                <input type="password" name="senha" required placeholder="Crie uma senha">
                <label>Telefone / WhatsApp</label>
                <input type="text" name="telefone" placeholder="(11) 99999-9999">
                <label>Endereço de Entrega</label>
                <input type="text" name="endereco" required placeholder="Rua, número, bairro">
                <button type="submit" class="btn btn-success">CRIAR CONTA</button>
            </form>
        </div>
    </div>
</main>
</body>
</html>
