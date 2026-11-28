-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Tempo de geração: 27/11/2026 às 18:20
-- Versão do servidor: 10.4.32-MariaDB
-- Versão do PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Banco de dados: `ds`
--

-- --------------------------------------------------------

--
-- Estrutura para tabela `tb_avaliacoes`
--

CREATE TABLE `tb_avaliacoes` (
  `id_avaliacao` int(11) NOT NULL,
  `id_cliente` int(11) NOT NULL,
  `nota` int(11) NOT NULL CHECK (`nota` between 1 and 5),
  `comentario` text NOT NULL,
  `data_avaliacao` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Despejando dados para a tabela `tb_avaliacoes`
--

INSERT INTO `tb_avaliacoes` (`id_avaliacao`, `id_cliente`, `nota`, `comentario`, `data_avaliacao`) VALUES
(1, 1, 5, 'Lanche chegou quentinho e muito rápido! Recomendo demais.', '2026-11-27 16:43:56'),
(2, 2, 1, 'AMEI, ATRASOU MUITO', '2026-11-27 16:52:56');

-- --------------------------------------------------------

--
-- Estrutura para tabela `tb_cardapio`
--

CREATE TABLE `tb_cardapio` (
  `id_produto` int(11) NOT NULL,
  `nome` varchar(120) NOT NULL,
  `descricao` text DEFAULT NULL,
  `preco` decimal(10,2) NOT NULL,
  `categoria` varchar(60) DEFAULT 'Lanches',
  `imagem` varchar(255) DEFAULT '',
  `disponivel` tinyint(1) DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Despejando dados para a tabela `tb_cardapio`
--

INSERT INTO `tb_cardapio` (`id_produto`, `nome`, `descricao`, `preco`, `categoria`, `imagem`, `disponivel`) VALUES
(1, 'X-Burger Artesanal', 'Pão brioche, hambúrguer 180g, queijo cheddar e molho especial.', 28.90, 'Lanches', '', 1),
(2, 'Pizza Calabresa', 'Massa artesanal, molho de tomate, mussarela, calabresa e cebola.', 49.90, 'Pizzas', '', 1),
(3, 'Refrigerante Lata 350ml', 'Coca-Cola, Guaraná ou Fanta gelada.', 6.50, 'Bebidas', '', 1),
(4, 'Pizza maçon', 'Ingredientes secretos', 69.90, 'Pizzas', 'uploads/cardapio/prod_1795798689.jpg', 1),
(5, 'Milkshake de Chocolate', 'Leite, Chocolate, Creme, Aromatizantes e Adoçantes', 19.99, 'Sobremesas', '', 1),
(6, 'Macarrão Talharim', 'massa talharim, tomates maduros (ou molho pronto), alho, cebola, azeite de oliva, sal e manjericão', 32.90, 'Pratos', '', 1);

-- --------------------------------------------------------

--
-- Estrutura para tabela `tb_chat`
--

CREATE TABLE `tb_chat` (
  `id_mensagem` int(11) NOT NULL,
  `id_pedido` int(11) NOT NULL,
  `remetente` enum('cliente','adm') NOT NULL,
  `mensagem` text NOT NULL,
  `data_envio` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Despejando dados para a tabela `tb_chat`
--

INSERT INTO `tb_chat` (`id_mensagem`, `id_pedido`, `remetente`, `mensagem`, `data_envio`) VALUES
(1, 1, 'adm', 'Pedido recebido! Já enviamos para a cozinha.', '2026-11-27 16:49:32'),
(2, 1, 'cliente', 'olá boa tarde, meu lanche está atrasado', '2026-11-27 16:49:54'),
(3, 1, 'adm', 'olá, o pedido já está a caminho da sua amável residência!', '2026-11-27 16:51:40'),
(4, 1, 'cliente', '10', '2026-11-27 16:52:08'),
(5, 1, 'cliente', '9', '2026-11-27 16:52:09'),
(6, 1, 'cliente', '8', '2026-11-27 16:52:10'),
(7, 1, 'cliente', '7', '2026-11-27 16:52:10'),
(8, 1, 'cliente', '6', '2026-11-27 16:52:11'),
(9, 1, 'cliente', '5', '2026-11-27 16:52:12'),
(10, 1, 'cliente', '4', '2026-11-27 16:52:13'),
(11, 1, 'cliente', '3', '2026-11-27 16:52:13'),
(12, 1, 'cliente', '2', '2026-11-27 16:52:14'),
(13, 1, 'cliente', '1', '2026-11-27 16:52:14'),
(14, 1, 'cliente', '0', '2026-11-27 16:52:15'),
(15, 1, 'cliente', 'olá boa tarde, meu lanche está atrasado', '2026-11-27 16:52:19');

-- --------------------------------------------------------

--
-- Estrutura para tabela `tb_clientes`
--

CREATE TABLE `tb_clientes` (
  `id_cliente` int(11) NOT NULL,
  `nome` varchar(120) NOT NULL,
  `email` varchar(150) NOT NULL,
  `senha` varchar(255) NOT NULL,
  `telefone` varchar(30) DEFAULT '',
  `endereco` varchar(255) DEFAULT '',
  `data_cadastro` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Despejando dados para a tabela `tb_clientes`
--

INSERT INTO `tb_clientes` (`id_cliente`, `nome`, `email`, `senha`, `telefone`, `endereco`, `data_cadastro`) VALUES
(1, 'João Silva', 'joao@email.com', '1234', '(11) 99999-1111', 'Rua das Flores, 120 - Centro', '2026-11-27 16:43:56'),
(2, 'Leandro Pinheiro Romano', 'dandao@gmail.com', 'dandao123', '5511312312321', 'rua lindao 67', '2026-11-27 16:48:56');

-- --------------------------------------------------------

--
-- Estrutura para tabela `tb_pedidos`
--

CREATE TABLE `tb_pedidos` (
  `id_pedido` int(11) NOT NULL,
  `id_cliente` int(11) NOT NULL,
  `itens_resumo` text NOT NULL,
  `total` decimal(10,2) NOT NULL,
  `status` enum('Na cozinha','Atrasado','Chegando','Entregue') DEFAULT 'Na cozinha',
  `observacao` varchar(255) DEFAULT '',
  `data_pedido` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Despejando dados para a tabela `tb_pedidos`
--

INSERT INTO `tb_pedidos` (`id_pedido`, `id_cliente`, `itens_resumo`, `total`, `status`, `observacao`, `data_pedido`) VALUES
(1, 2, '52x X-Burger Artesanal', 1502.80, 'Chegando', '', '2026-11-27 16:49:32');

-- --------------------------------------------------------

--
-- Estrutura para tabela `tb_pedido_itens`
--

CREATE TABLE `tb_pedido_itens` (
  `id_item` int(11) NOT NULL,
  `id_pedido` int(11) NOT NULL,
  `id_produto` int(11) NOT NULL,
  `quantidade` int(11) NOT NULL,
  `preco_unitario` decimal(10,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Despejando dados para a tabela `tb_pedido_itens`
--

INSERT INTO `tb_pedido_itens` (`id_item`, `id_pedido`, `id_produto`, `quantidade`, `preco_unitario`) VALUES
(1, 1, 1, 52, 28.90);

-- --------------------------------------------------------

--
-- Estrutura para tabela `tb_usuarios`
--

CREATE TABLE `tb_usuarios` (
  `id_usuario` int(11) NOT NULL,
  `usuario` varchar(100) NOT NULL,
  `email` varchar(150) NOT NULL,
  `senha` varchar(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Despejando dados para a tabela `tb_usuarios`
--

INSERT INTO `tb_usuarios` (`id_usuario`, `usuario`, `email`, `senha`) VALUES
(1, 'admin', 'admin@sistema.com', '1234'),
(2, 'moquidesia', 'moquidesia@gmail.com', 'moquidesia123');

--
-- Índices para tabelas despejadas
--

--
-- Índices de tabela `tb_avaliacoes`
--
ALTER TABLE `tb_avaliacoes`
  ADD PRIMARY KEY (`id_avaliacao`),
  ADD KEY `id_cliente` (`id_cliente`);

--
-- Índices de tabela `tb_cardapio`
--
ALTER TABLE `tb_cardapio`
  ADD PRIMARY KEY (`id_produto`);

--
-- Índices de tabela `tb_chat`
--
ALTER TABLE `tb_chat`
  ADD PRIMARY KEY (`id_mensagem`),
  ADD KEY `id_pedido` (`id_pedido`);

--
-- Índices de tabela `tb_clientes`
--
ALTER TABLE `tb_clientes`
  ADD PRIMARY KEY (`id_cliente`),
  ADD UNIQUE KEY `email` (`email`);

--
-- Índices de tabela `tb_pedidos`
--
ALTER TABLE `tb_pedidos`
  ADD PRIMARY KEY (`id_pedido`),
  ADD KEY `id_cliente` (`id_cliente`);

--
-- Índices de tabela `tb_pedido_itens`
--
ALTER TABLE `tb_pedido_itens`
  ADD PRIMARY KEY (`id_item`),
  ADD KEY `id_pedido` (`id_pedido`),
  ADD KEY `id_produto` (`id_produto`);

--
-- Índices de tabela `tb_usuarios`
--
ALTER TABLE `tb_usuarios`
  ADD PRIMARY KEY (`id_usuario`);

--
-- AUTO_INCREMENT para tabelas despejadas
--

--
-- AUTO_INCREMENT de tabela `tb_avaliacoes`
--
ALTER TABLE `tb_avaliacoes`
  MODIFY `id_avaliacao` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT de tabela `tb_cardapio`
--
ALTER TABLE `tb_cardapio`
  MODIFY `id_produto` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT de tabela `tb_chat`
--
ALTER TABLE `tb_chat`
  MODIFY `id_mensagem` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=16;

--
-- AUTO_INCREMENT de tabela `tb_clientes`
--
ALTER TABLE `tb_clientes`
  MODIFY `id_cliente` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT de tabela `tb_pedidos`
--
ALTER TABLE `tb_pedidos`
  MODIFY `id_pedido` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT de tabela `tb_pedido_itens`
--
ALTER TABLE `tb_pedido_itens`
  MODIFY `id_item` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT de tabela `tb_usuarios`
--
ALTER TABLE `tb_usuarios`
  MODIFY `id_usuario` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- Restrições para tabelas despejadas
--

--
-- Restrições para tabelas `tb_avaliacoes`
--
ALTER TABLE `tb_avaliacoes`
  ADD CONSTRAINT `tb_avaliacoes_ibfk_1` FOREIGN KEY (`id_cliente`) REFERENCES `tb_clientes` (`id_cliente`) ON DELETE CASCADE;

--
-- Restrições para tabelas `tb_chat`
--
ALTER TABLE `tb_chat`
  ADD CONSTRAINT `tb_chat_ibfk_1` FOREIGN KEY (`id_pedido`) REFERENCES `tb_pedidos` (`id_pedido`) ON DELETE CASCADE;

--
-- Restrições para tabelas `tb_pedidos`
--
ALTER TABLE `tb_pedidos`
  ADD CONSTRAINT `tb_pedidos_ibfk_1` FOREIGN KEY (`id_cliente`) REFERENCES `tb_clientes` (`id_cliente`) ON DELETE CASCADE;

--
-- Restrições para tabelas `tb_pedido_itens`
--
ALTER TABLE `tb_pedido_itens`
  ADD CONSTRAINT `tb_pedido_itens_ibfk_1` FOREIGN KEY (`id_pedido`) REFERENCES `tb_pedidos` (`id_pedido`) ON DELETE CASCADE,
  ADD CONSTRAINT `tb_pedido_itens_ibfk_2` FOREIGN KEY (`id_produto`) REFERENCES `tb_cardapio` (`id_produto`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
