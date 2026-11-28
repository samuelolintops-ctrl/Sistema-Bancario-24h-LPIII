import tkinter as tk
from tkinter import messagebox


class TelaInicialMixin:
    '''
    Tela de boas-vindas (menu inicial) e tela de login.
    '''
    # =========================================================================
    # MENU INICIAL E LOGIN
    # =========================================================================

    def _tela_menu_inicial(self) -> None:
        self._limpar_tela()
        self._usuario_logado = None

        sem_gerentes = len(self._banco.gerentes) == 0
        altura_card = 360 if sem_gerentes else 310
        card = self._criar_card_flutuante(largura=450, altura=altura_card)

        faixa = tk.Frame(card, bg=self.COR_CABECALHO, height=10)
        faixa.pack(fill="x")
        tk.Frame(card, bg=self.COR_PRIMARIA, height=4).pack(fill="x")

        tk.Label(
            card,
            text=f"BEM-VINDO AO\n{self._banco.nome_do_banco.upper()}",
            font=("Arial", 16, "bold"),
            bg=self.COR_CARD,
            fg=self.COR_CABECALHO,
            wraplength=390,
            justify="center",
        ).pack(pady=(32, 6))

        tk.Label(
            card,
            text="Autoatendimento e Gestão Bancária 24h",
            font=("Arial", 9),
            bg=self.COR_CARD,
            fg=self.COR_SUBTEXTO,
        ).pack(pady=(0, 22))

        tk.Button(
            card,
            text="1. Login (Cliente / Gerente)",
            font=("Arial", 10, "bold"),
            width=32,
            height=2,
            bg=self.COR_PRIMARIA,
            fg=self.COR_BRANCO,
            activebackground=self.COR_PRIMARIA_HOVER,
            activeforeground=self.COR_BRANCO,
            relief="flat",
            cursor="hand2",
            command=self._tela_login,
        ).pack(pady=6)

        if sem_gerentes:
            tk.Button(
                card,
                text="2. Cadastrar Primeiro Gerente",
                font=("Arial", 10, "bold"),
                width=32,
                height=2,
                bg=self.COR_PRIMARIA,
                fg=self.COR_BRANCO,
                activebackground=self.COR_PRIMARIA_HOVER,
                activeforeground=self.COR_BRANCO,
                relief="flat",
                cursor="hand2",
                command=lambda: self._tela_cadastro_usuario(eh_gerente=True, gerente=None),
            ).pack(pady=6)

        tk.Button(
            card,
            text="0. Sair do Sistema",
            font=("Arial", 10, "bold"),
            width=32,
            height=1,
            bg=self.COR_CABECALHO,
            fg=self.COR_BRANCO,
            activebackground=self.COR_TEXTO,
            activeforeground=self.COR_BRANCO,
            relief="flat",
            cursor="hand2",
            command=self._sair_sistema,
        ).pack(pady=(12, 0), ipady=4)

    def _tela_login(self) -> None:
        self._limpar_tela()

        card = self._criar_card_flutuante(largura=400, altura=395)
        tk.Frame(card, bg=self.COR_CABECALHO, height=8).pack(fill="x")
        tk.Frame(card, bg=self.COR_PRIMARIA, height=3).pack(fill="x")

        tk.Label(
            card,
            text="Acesso ao Sistema",
            font=("Arial", 16, "bold"),
            bg=self.COR_CARD,
            fg=self.COR_CABECALHO,
        ).pack(pady=(26, 4))

        tk.Label(
            card,
            text="Informe seu CPF e senha para continuar",
            font=("Arial", 9),
            bg=self.COR_CARD,
            fg=self.COR_SUBTEXTO,
        ).pack(pady=(0, 20))

        form = tk.Frame(card, bg=self.COR_CARD)
        form.pack(padx=40, fill="x")

        tk.Label(
            form,
            text="CPF:",
            font=("Arial", 10, "bold"),
            bg=self.COR_CARD,
            fg=self.COR_TEXTO,
        ).pack(anchor="w")

        entry_cpf = tk.Entry(
            form,
            font=("Arial", 11),
            bg=self.COR_INPUT,
            fg=self.COR_TEXTO,
            insertbackground=self.COR_TEXTO,
            relief="flat",
            highlightthickness=1,
            highlightbackground=self.COR_SOMBRA,
            highlightcolor=self.COR_PRIMARIA,
        )
        entry_cpf.pack(fill="x", ipady=5, pady=(3, 14))
        entry_cpf.focus()

        tk.Label(
            form,
            text="Senha:",
            font=("Arial", 10, "bold"),
            bg=self.COR_CARD,
            fg=self.COR_TEXTO,
        ).pack(anchor="w")

        entry_senha = tk.Entry(
            form,
            font=("Arial", 11),
            show="*",
            bg=self.COR_INPUT,
            fg=self.COR_TEXTO,
            insertbackground=self.COR_TEXTO,
            relief="flat",
            highlightthickness=1,
            highlightbackground=self.COR_SOMBRA,
            highlightcolor=self.COR_PRIMARIA,
        )
        entry_senha.pack(fill="x", ipady=5, pady=(3, 22))

        def autenticar(_event=None):
            cpf_str = entry_cpf.get().strip()
            senha = entry_senha.get().strip()

            if not cpf_str or not senha:
                messagebox.showwarning("Aviso", "Preencha CPF e senha.", parent=self._root)
                return

            gerente = self._banco.buscar_gerente(cpf_str)
            cliente = self._banco.buscar_cliente(cpf_str)

            gerente_ok = gerente is not None and gerente.autenticar(senha)
            cliente_ok = cliente is not None and cliente.autenticar(senha)

            if not gerente_ok and not cliente_ok:
                messagebox.showerror("Erro", "CPF ou senha incorretos.", parent=self._root)
                return

            if gerente_ok and cliente_ok and gerente is not None and cliente is not None:
                entrar_gerente = messagebox.askyesno(
                    "Escolher Perfil",
                    "Este CPF possui cadastro de Gerente e de Cliente.\n"
                    "Deseja acessar o Painel do Gerente?\n\n"
                    "(Clique em 'Não' para entrar na Área do Cliente)",
                    parent=self._root,
                )
                if entrar_gerente:
                    self._usuario_logado = gerente
                    self._menu_gerente(gerente)
                else:
                    self._usuario_logado = cliente
                    self._menu_cliente(cliente)
            elif gerente_ok and gerente is not None:
                self._usuario_logado = gerente
                self._menu_gerente(gerente)
            elif cliente is not None:
                self._usuario_logado = cliente
                self._menu_cliente(cliente)

        entry_cpf.bind("<Return>", lambda _event: entry_senha.focus())
        entry_senha.bind("<Return>", autenticar)

        tk.Button(
            form,
            text="Entrar",
            font=("Arial", 10, "bold"),
            bg=self.COR_PRIMARIA,
            fg=self.COR_BRANCO,
            activebackground=self.COR_PRIMARIA_HOVER,
            activeforeground=self.COR_BRANCO,
            relief="flat",
            cursor="hand2",
            command=autenticar,
        ).pack(fill="x", ipady=6, pady=(0, 8))

        tk.Button(
            form,
            text="Voltar",
            font=("Arial", 9, "bold"),
            bg=self.COR_BOTAO_SEC,
            fg=self.COR_CABECALHO,
            activebackground=self.COR_SOMBRA,
            activeforeground=self.COR_CABECALHO,
            relief="flat",
            cursor="hand2",
            command=self._tela_menu_inicial,
        ).pack(fill="x", ipady=4)