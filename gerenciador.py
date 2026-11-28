import os
import shutil
import time
import mysql.connector
from PyQt6 import uic
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QWidget, QMessageBox, QTableWidgetItem, QFileDialog

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class TelaGerenciador(QWidget):
    def __init__(self, gerenciador):
        super().__init__()
        self.gerenciador = gerenciador
        uic.loadUi(os.path.join(BASE_DIR, "gerenciador.ui"), self)

        os.makedirs(os.path.join(BASE_DIR, "uploads", "cardapio"), exist_ok=True)
        self.pedido_atual_id = None

        self.btn_sair.clicked.connect(self.fazer_logout)

        # ABA 1: CLIENTES (tb_clientes)
        self.btn_cli_adicionar.clicked.connect(self.adicionar_cliente)
        self.btn_cli_atualizar.clicked.connect(self.atualizar_cliente)
        self.btn_cli_deletar.clicked.connect(self.deletar_cliente)
        self.btn_cli_limpar.clicked.connect(self.limpar_campos_cliente)
        self.tabela_clientes.itemClicked.connect(self.preencher_cliente_ao_clicar)
        self.txt_busca_cliente.textChanged.connect(self.carregar_clientes)
        self.cmb_filtro_cliente.currentIndexChanged.connect(self.carregar_clientes)

        # ABA 2: CARDÁPIO (tb_cardapio)
        self.btn_selecionar_foto.clicked.connect(self.selecionar_foto_produto)
        self.btn_prod_adicionar.clicked.connect(self.adicionar_produto)
        self.btn_prod_atualizar.clicked.connect(self.atualizar_produto)
        self.btn_prod_deletar.clicked.connect(self.deletar_produto)
        self.btn_prod_limpar.clicked.connect(self.limpar_campos_produto)
        self.tabela_cardapio.itemClicked.connect(self.preencher_produto_ao_clicar)

        # ABA 3: PEDIDOS & MINI CHAT
        self.btn_atualizar_pedidos.clicked.connect(self.carregar_pedidos)
        self.cmb_filtro_status.currentIndexChanged.connect(self.carregar_pedidos)
        self.tabela_pedidos.itemClicked.connect(self.selecionar_pedido)
        self.btn_salvar_status.clicked.connect(self.alterar_status_pedido)
        self.btn_chat_enviar.clicked.connect(self.enviar_mensagem_chat)
        self.txt_chat_mensagem.returnPressed.connect(self.enviar_mensagem_chat)

        # ABA 4: AVALIAÇÕES & FEEDBACKS
        self.cmb_filtro_nota.currentIndexChanged.connect(self.carregar_avaliacoes)
        self.txt_busca_avaliacao.textChanged.connect(self.carregar_avaliacoes)
        self.tabela_avaliacoes.itemClicked.connect(self.exibir_detalhe_avaliacao)

        # Atualização automática em tempo real a cada 3 segundos
        self.timer_tempo_real = QTimer(self)
        self.timer_tempo_real.timeout.connect(self.atualizar_tempo_real)
        self.timer_tempo_real.start(3000)

    def connect(self):
        return mysql.connector.connect(
            user="root",
            password="", 
            host="localhost",
            database="ds"
        )

    def definir_usuario(self, nome_usuario):
        self.lbl_usuario_logado.setText(f"👤 Logado como: {nome_usuario}")

    def carregar_dados(self):
        self.carregar_clientes()
        self.carregar_cardapio()
        self.carregar_pedidos()
        self.carregar_avaliacoes()

    def atualizar_tempo_real(self):
        if not self.isVisible():
            return
        aba = self.tabWidget.currentIndex()
        if aba == 0 and not self.txt_busca_cliente.text().strip():
            self.carregar_clientes()
        elif aba == 2:
            self.carregar_pedidos()
            if self.pedido_atual_id:
                self.carregar_mensagens_chat()
        elif aba == 3 and not self.txt_busca_avaliacao.text().strip():
            self.carregar_avaliacoes()

    # =========================================================================
    # MÓDULO 1: CRUD CLIENTES COM PESQUISA FILTRADA (tb_clientes)
    # =========================================================================
    def carregar_clientes(self):
        termo = self.txt_busca_cliente.text().strip()
        filtro = self.cmb_filtro_cliente.currentText()

        try:
            conn = self.connect()
            cursor = conn.cursor()

            base_sql = "SELECT id_cliente, nome, email, senha, telefone, endereco FROM tb_clientes"
            params = []

            if termo:
                if filtro == "Nome":
                    base_sql += " WHERE nome LIKE %s"
                    params.append(f"%{termo}%")
                elif filtro == "E-mail":
                    base_sql += " WHERE email LIKE %s"
                    params.append(f"%{termo}%")
                elif filtro == "Telefone":
                    base_sql += " WHERE telefone LIKE %s"
                    params.append(f"%{termo}%")
                elif filtro == "ID":
                    base_sql += " WHERE CAST(id_cliente AS CHAR) LIKE %s"
                    params.append(f"%{termo}%")
                else:
                    base_sql += " WHERE nome LIKE %s OR email LIKE %s OR telefone LIKE %s OR endereco LIKE %s"
                    params.extend([f"%{termo}%"] * 4)

            base_sql += " ORDER BY id_cliente DESC"
            cursor.execute(base_sql, tuple(params))
            dados = cursor.fetchall()

            self.tabela_clientes.setRowCount(len(dados))
            for row_idx, row in enumerate(dados):
                for col_idx, val in enumerate(row):
                    self.tabela_clientes.setItem(row_idx, col_idx, QTableWidgetItem(str(val or "")))

            cursor.close()
            conn.close()
        except Exception as e:
            print(f"Erro ao carregar clientes: {e}")

    def adicionar_cliente(self):
        nome = self.txt_cli_nome.text().strip()
        email = self.txt_cli_email.text().strip()
        senha = self.txt_cli_senha.text().strip()
        telefone = self.txt_cli_telefone.text().strip()
        endereco = self.txt_cli_endereco.text().strip()

        if not nome or not email or not senha:
            self.mostrar_mensagem("Aviso", "Preencha pelo menos Nome, E-mail e Senha!", QMessageBox.Icon.Warning)
            return

        try:
            conn = self.connect()
            cursor = conn.cursor()
            sql = "INSERT INTO tb_clientes (nome, email, senha, telefone, endereco) VALUES (%s, %s, %s, %s, %s)"
            cursor.execute(sql, (nome, email, senha, telefone, endereco))
            conn.commit()
            cursor.close()
            conn.close()

            self.limpar_campos_cliente()
            self.carregar_clientes()
            self.mostrar_mensagem("Sucesso", "Cliente cadastrado com sucesso!", QMessageBox.Icon.Information)
        except Exception as e:
            self.mostrar_mensagem("ERRO", f"Erro ao cadastrar cliente: {e}", QMessageBox.Icon.Critical)

    def atualizar_cliente(self):
        id_cli = self.txt_cli_id.text().strip()
        if not id_cli:
            self.mostrar_mensagem("Aviso", "Selecione um cliente na tabela para atualizar!", QMessageBox.Icon.Warning)
            return

        try:
            conn = self.connect()
            cursor = conn.cursor()
            sql = """UPDATE tb_clientes
                     SET nome=%s, email=%s, senha=%s, telefone=%s, endereco=%s
                     WHERE id_cliente=%s"""
            cursor.execute(sql, (
                self.txt_cli_nome.text().strip(),
                self.txt_cli_email.text().strip(),
                self.txt_cli_senha.text().strip(),
                self.txt_cli_telefone.text().strip(),
                self.txt_cli_endereco.text().strip(),
                id_cli
            ))
            conn.commit()
            cursor.close()
            conn.close()

            self.limpar_campos_cliente()
            self.carregar_clientes()
            self.mostrar_mensagem("Sucesso", "Dados do cliente atualizados!", QMessageBox.Icon.Information)
        except Exception as e:
            self.mostrar_mensagem("ERRO", f"Erro ao atualizar cliente: {e}", QMessageBox.Icon.Critical)

    def deletar_cliente(self):
        id_cli = self.txt_cli_id.text().strip()
        if not id_cli:
            self.mostrar_mensagem("Aviso", "Selecione um cliente na tabela para deletar!", QMessageBox.Icon.Warning)
            return

        resp = QMessageBox.question(
            self, "Confirmar", f"Deseja excluir o cliente ID {id_cli}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if resp == QMessageBox.StandardButton.Yes:
            try:
                conn = self.connect()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM tb_clientes WHERE id_cliente=%s", (id_cli,))
                conn.commit()
                cursor.close()
                conn.close()

                self.limpar_campos_cliente()
                self.carregar_clientes()
                self.mostrar_mensagem("Sucesso", "Cliente removido!", QMessageBox.Icon.Information)
            except Exception as e:
                self.mostrar_mensagem("ERRO", f"Erro ao deletar cliente: {e}", QMessageBox.Icon.Critical)

    def preencher_cliente_ao_clicar(self, item):
        linha = item.row()
        self.txt_cli_id.setText(self.tabela_clientes.item(linha, 0).text())
        self.txt_cli_nome.setText(self.tabela_clientes.item(linha, 1).text())
        self.txt_cli_email.setText(self.tabela_clientes.item(linha, 2).text())
        self.txt_cli_senha.setText(self.tabela_clientes.item(linha, 3).text())
        self.txt_cli_telefone.setText(self.tabela_clientes.item(linha, 4).text())
        self.txt_cli_endereco.setText(self.tabela_clientes.item(linha, 5).text())

    def limpar_campos_cliente(self):
        self.txt_cli_id.clear()
        self.txt_cli_nome.clear()
        self.txt_cli_email.clear()
        self.txt_cli_senha.clear()
        self.txt_cli_telefone.clear()
        self.txt_cli_endereco.clear()

    # =========================================================================
    # MÓDULO 2: GERENCIAMENTO DE CARDÁPIO E FOTOS (tb_cardapio)
    # =========================================================================
    def selecionar_foto_produto(self):
        caminho_origem, _ = QFileDialog.getOpenFileName(
            self, "Selecionar Foto do Produto", "",
            "Imagens (*.png *.jpg *.jpeg *.webp)"
        )
        if caminho_origem:
            extensao = os.path.splitext(caminho_origem)[1].lower()
            novo_nome = f"prod_{int(time.time())}{extensao}"
            destino_relativo = f"uploads/cardapio/{novo_nome}"
            destino_absoluto = os.path.join(BASE_DIR, "uploads", "cardapio", novo_nome)
            shutil.copy2(caminho_origem, destino_absoluto)

            self.txt_prod_imagem.setText(destino_relativo)
            self.exibir_preview_foto(destino_relativo)

    def exibir_preview_foto(self, caminho):
        caminho_completo = os.path.join(BASE_DIR, caminho) if caminho else ""
        if caminho_completo and os.path.exists(caminho_completo):
            pixmap = QPixmap(caminho_completo)
            self.lbl_preview_imagem.setPixmap(
                pixmap.scaled(320, 125, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            )
        else:
            self.lbl_preview_imagem.clear()
            self.lbl_preview_imagem.setText("Sem foto anexada")

    def carregar_cardapio(self):
        try:
            conn = self.connect()
            cursor = conn.cursor()
            cursor.execute("SELECT id_produto, nome, categoria, preco, descricao, imagem FROM tb_cardapio ORDER BY id_produto DESC")
            dados = cursor.fetchall()

            self.tabela_cardapio.setRowCount(len(dados))
            for row_idx, row in enumerate(dados):
                for col_idx, val in enumerate(row):
                    texto = f"{val:.2f}" if col_idx == 3 and val is not None else str(val or "")
                    self.tabela_cardapio.setItem(row_idx, col_idx, QTableWidgetItem(texto))

            cursor.close()
            conn.close()
        except Exception as e:
            self.mostrar_mensagem("ERRO", f"Erro ao carregar cardápio: {e}", QMessageBox.Icon.Critical)

    def adicionar_produto(self):
        nome = self.txt_prod_nome.text().strip()
        categoria = self.cmb_prod_categoria.currentText()
        preco_txt = self.txt_prod_preco.text().strip().replace(",", ".")
        descricao = self.txt_prod_descricao.text().strip()
        imagem = self.txt_prod_imagem.text().strip()

        if not nome or not preco_txt:
            self.mostrar_mensagem("Aviso", "Informe o nome e o preço do item!", QMessageBox.Icon.Warning)
            return

        try:
            preco = float(preco_txt)
            conn = self.connect()
            cursor = conn.cursor()
            sql = "INSERT INTO tb_cardapio (nome, categoria, preco, descricao, imagem) VALUES (%s, %s, %s, %s, %s)"
            cursor.execute(sql, (nome, categoria, preco, descricao, imagem))
            conn.commit()
            cursor.close()
            conn.close()

            self.limpar_campos_produto()
            self.carregar_cardapio()
            self.mostrar_mensagem("Sucesso", "Item adicionado ao cardápio!", QMessageBox.Icon.Information)
        except ValueError:
            self.mostrar_mensagem("Aviso", "Digite um preço válido (ex: 25.50).", QMessageBox.Icon.Warning)
        except Exception as e:
            self.mostrar_mensagem("ERRO", f"Erro ao adicionar produto: {e}", QMessageBox.Icon.Critical)

    def atualizar_produto(self):
        id_prod = self.txt_prod_id.text().strip()
        if not id_prod:
            self.mostrar_mensagem("Aviso", "Selecione um item do cardápio para atualizar!", QMessageBox.Icon.Warning)
            return

        try:
            preco = float(self.txt_prod_preco.text().strip().replace(",", "."))
            conn = self.connect()
            cursor = conn.cursor()
            sql = """UPDATE tb_cardapio
                     SET nome=%s, categoria=%s, preco=%s, descricao=%s, imagem=%s
                     WHERE id_produto=%s"""
            cursor.execute(sql, (
                self.txt_prod_nome.text().strip(),
                self.cmb_prod_categoria.currentText(),
                preco,
                self.txt_prod_descricao.text().strip(),
                self.txt_prod_imagem.text().strip(),
                id_prod
            ))
            conn.commit()
            cursor.close()
            conn.close()

            self.limpar_campos_produto()
            self.carregar_cardapio()
            self.mostrar_mensagem("Sucesso", "Cardápio / Preço atualizado!", QMessageBox.Icon.Information)
        except ValueError:
            self.mostrar_mensagem("Aviso", "Digite um preço numérico válido.", QMessageBox.Icon.Warning)
        except Exception as e:
            self.mostrar_mensagem("ERRO", f"Erro ao atualizar produto: {e}", QMessageBox.Icon.Critical)

    def deletar_produto(self):
        id_prod = self.txt_prod_id.text().strip()
        if not id_prod:
            self.mostrar_mensagem("Aviso", "Selecione um item para excluir!", QMessageBox.Icon.Warning)
            return

        resp = QMessageBox.question(
            self, "Confirmar", f"Remover o item ID {id_prod} do cardápio?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if resp == QMessageBox.StandardButton.Yes:
            try:
                conn = self.connect()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM tb_cardapio WHERE id_produto=%s", (id_prod,))
                conn.commit()
                cursor.close()
                conn.close()

                self.limpar_campos_produto()
                self.carregar_cardapio()
                self.mostrar_mensagem("Sucesso", "Item removido do cardápio!", QMessageBox.Icon.Information)
            except Exception as e:
                self.mostrar_mensagem("ERRO", f"Erro ao remover item: {e}", QMessageBox.Icon.Critical)

    def preencher_produto_ao_clicar(self, item):
        linha = item.row()
        self.txt_prod_id.setText(self.tabela_cardapio.item(linha, 0).text())
        self.txt_prod_nome.setText(self.tabela_cardapio.item(linha, 1).text())
        self.cmb_prod_categoria.setCurrentText(self.tabela_cardapio.item(linha, 2).text())
        self.txt_prod_preco.setText(self.tabela_cardapio.item(linha, 3).text())
        self.txt_prod_descricao.setText(self.tabela_cardapio.item(linha, 4).text())
        caminho_img = self.tabela_cardapio.item(linha, 5).text()
        self.txt_prod_imagem.setText(caminho_img)
        self.exibir_preview_foto(caminho_img)

    def limpar_campos_produto(self):
        self.txt_prod_id.clear()
        self.txt_prod_nome.clear()
        self.txt_prod_preco.clear()
        self.txt_prod_descricao.clear()
        self.txt_prod_imagem.clear()
        self.lbl_preview_imagem.clear()
        self.lbl_preview_imagem.setText("Pré-visualização da foto")

    # =========================================================================
    # MÓDULO 3: GESTÃO DE PEDIDOS + STATUS + MINI CHAT (tb_pedidos & tb_chat)
    # =========================================================================
    def carregar_pedidos(self):
        filtro_status = self.cmb_filtro_status.currentText()
        try:
            conn = self.connect()
            cursor = conn.cursor()
            sql = """
                SELECT p.id_pedido, c.nome, p.itens_resumo, p.total, p.status,
                       DATE_FORMAT(p.data_pedido, '%d/%m %H:%i')
                FROM tb_pedidos p
                JOIN tb_clientes c ON p.id_cliente = c.id_cliente
            """
            params = []
            if filtro_status != "Todos":
                sql += " WHERE p.status = %s"
                params.append(filtro_status)

            sql += " ORDER BY p.id_pedido DESC"
            cursor.execute(sql, tuple(params))
            dados = cursor.fetchall()

            self.tabela_pedidos.setRowCount(len(dados))
            for row_idx, row in enumerate(dados):
                for col_idx, val in enumerate(row):
                    texto = f"{val:.2f}" if col_idx == 3 else str(val or "")
                    self.tabela_pedidos.setItem(row_idx, col_idx, QTableWidgetItem(texto))

            cursor.close()
            conn.close()
        except Exception as e:
            print(f"Erro ao carregar pedidos: {e}")

    def selecionar_pedido(self, item):
        linha = item.row()
        self.pedido_atual_id = int(self.tabela_pedidos.item(linha, 0).text())
        cliente_nome = self.tabela_pedidos.item(linha, 1).text()
        status_atual = self.tabela_pedidos.item(linha, 4).text()

        self.lbl_pedido_selecionado.setText(f"Pedido #{self.pedido_atual_id} - {cliente_nome}")
        self.cmb_status_pedido.setCurrentText(status_atual)

        try:
            conn = self.connect()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT c.telefone, c.endereco, p.observacao, p.itens_resumo
                FROM tb_pedidos p
                JOIN tb_clientes c ON p.id_cliente = c.id_cliente
                WHERE p.id_pedido = %s
            """, (self.pedido_atual_id,))
            det = cursor.fetchone()
            cursor.close()
            conn.close()

            if det:
                tel, end, obs, itens = det
                self.txt_detalhes_entrega.setPlainText(
                    f"📞 Tel: {tel or 'Não informado'}\n"
                    f"📍 Endereço: {end or 'Não informado'}\n"
                    f"📝 Obs: {obs or 'Nenhuma'} | Itens: {itens}"
                )
        except Exception as e:
            print(f"Erro detalhes pedido: {e}")

        self.carregar_mensagens_chat()

    def alterar_status_pedido(self):
        if not self.pedido_atual_id:
            self.mostrar_mensagem("Aviso", "Selecione um pedido na tabela primeiro!", QMessageBox.Icon.Warning)
            return

        novo_status = self.cmb_status_pedido.currentText()
        try:
            conn = self.connect()
            cursor = conn.cursor()
            cursor.execute("UPDATE tb_pedidos SET status=%s WHERE id_pedido=%s", (novo_status, self.pedido_atual_id))
            conn.commit()
            cursor.close()
            conn.close()

            self.carregar_pedidos()
            self.mostrar_mensagem("Status Atualizado", f"Pedido #{self.pedido_atual_id} marcado como '{novo_status}'.", QMessageBox.Icon.Information)
        except Exception as e:
            self.mostrar_mensagem("ERRO", f"Erro ao atualizar status: {e}", QMessageBox.Icon.Critical)

    def carregar_mensagens_chat(self):
        if not self.pedido_atual_id:
            return
        try:
            conn = self.connect()
            cursor = conn.cursor()
            cursor.execute(
                "SELECT remetente, mensagem, DATE_FORMAT(data_envio, '%H:%i') FROM tb_chat WHERE id_pedido=%s ORDER BY id_mensagem ASC",
                (self.pedido_atual_id,)
            )
            mensagens = cursor.fetchall()
            cursor.close()
            conn.close()

            linhas_html = []
            for rem, msg, hora in mensagens:
                if rem == "adm":
                    linhas_html.append(f"<div style='color:#1f618d; margin-bottom:6px;'><b>[Você - ADM {hora}]:</b> {msg}</div>")
                else:
                    linhas_html.append(f"<div style='color:#27ae60; margin-bottom:6px;'><b>[Cliente {hora}]:</b> {msg}</div>")

            self.txt_chat_historico.setHtml("".join(linhas_html))
            sb = self.txt_chat_historico.verticalScrollBar()
            sb.setValue(sb.maximum())
        except Exception as e:
            print(f"Erro chat: {e}")

    def enviar_mensagem_chat(self):
        if not self.pedido_atual_id:
            self.mostrar_mensagem("Aviso", "Selecione um pedido para enviar mensagem!", QMessageBox.Icon.Warning)
            return

        texto = self.txt_chat_mensagem.text().strip()
        if not texto:
            return

        try:
            conn = self.connect()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO tb_chat (id_pedido, remetente, mensagem) VALUES (%s, 'adm', %s)",
                (self.pedido_atual_id, texto)
            )
            conn.commit()
            cursor.close()
            conn.close()

            self.txt_chat_mensagem.clear()
            self.carregar_mensagens_chat()
        except Exception as e:
            self.mostrar_mensagem("ERRO", f"Erro ao enviar mensagem: {e}", QMessageBox.Icon.Critical)

    # =========================================================================
    # MÓDULO 4: LEITURA DE AVALIAÇÕES E FEEDBACKS (tb_avaliacoes)
    # =========================================================================
    def carregar_avaliacoes(self):
        filtro_nota = self.cmb_filtro_nota.currentText()
        termo = self.txt_busca_avaliacao.text().strip()

        try:
            conn = self.connect()
            cursor = conn.cursor()

            cursor.execute("SELECT COALESCE(AVG(nota), 0), COUNT(*) FROM tb_avaliacoes")
            media, total = cursor.fetchone()
            self.lbl_media_avaliacoes.setText(f"⭐ Média Geral: {media:.1f} / 5.0 ({total} avaliações)")

            sql = """
                SELECT a.id_avaliacao, c.nome, a.nota, a.comentario,
                       DATE_FORMAT(a.data_avaliacao, '%d/%m/%Y %H:%i')
                FROM tb_avaliacoes a
                JOIN tb_clientes c ON a.id_cliente = c.id_cliente
                WHERE 1=1
            """
            params = []

            if filtro_nota != "Todas as notas":
                nota_num = int(filtro_nota.split()[0])
                sql += " AND a.nota = %s"
                params.append(nota_num)

            if termo:
                sql += " AND (c.nome LIKE %s OR a.comentario LIKE %s)"
                params.extend([f"%{termo}%", f"%{termo}%"])

            sql += " ORDER BY a.id_avaliacao DESC"
            cursor.execute(sql, tuple(params))
            dados = cursor.fetchall()

            self.tabela_avaliacoes.setRowCount(len(dados))
            for row_idx, row in enumerate(dados):
                for col_idx, val in enumerate(row):
                    texto = f"{'★' * int(val)} ({val})" if col_idx == 2 else str(val or "")
                    self.tabela_avaliacoes.setItem(row_idx, col_idx, QTableWidgetItem(texto))

            cursor.close()
            conn.close()
        except Exception as e:
            print(f"Erro ao carregar avaliações: {e}")

    def exibir_detalhe_avaliacao(self, item):
        linha = item.row()
        cliente = self.tabela_avaliacoes.item(linha, 1).text()
        nota = self.tabela_avaliacoes.item(linha, 2).text()
        comentario = self.tabela_avaliacoes.item(linha, 3).text()
        data = self.tabela_avaliacoes.item(linha, 4).text()

        self.txt_detalhe_feedback.setPlainText(
            f"Cliente: {cliente}\n"
            f"Avaliação: {nota}\n"
            f"Data: {data}\n"
            f"{'-' * 35}\n\n"
            f"{comentario}"
        )

    def fazer_logout(self):
        self.pedido_atual_id = None
        self.limpar_campos_cliente()
        self.limpar_campos_produto()
        self.gerenciador.abrir_login()

    def mostrar_mensagem(self, titulo, texto, icone):
        msg = QMessageBox()
        msg.setWindowTitle(titulo)
        msg.setText(texto)
        msg.setIcon(icone)
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg.exec()
