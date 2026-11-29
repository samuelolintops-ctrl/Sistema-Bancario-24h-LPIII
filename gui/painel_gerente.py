from typing import Callable
import tkinter as tk
from tkinter import ttk, messagebox

from classes_banco import Gerente
from controladora import ErroBanco


class PainelGerenteMixin:
    '''
    Painel do gerente e suas janelas (abrir conta, encerrar conta, remover cliente).
    '''
    # =========================================================================
    # FLUXO DO GERENTE
    # =========================================================================

    def _menu_gerente(self, gerente: Gerente) -> None:
        self._limpar_tela()
        self._criar_cabecalho(
            f"PAINEL DO GERENTE: {gerente.nome} (Matrícula: {gerente.matricula})"
        )

        card = tk.Frame(
            self._root,
            bg=self.COR_CARD,
            highlightbackground=self.COR_BORDA,
            highlightthickness=1,
        )
        card.pack(fill="both", expand=True, padx=20, pady=16)

        acoes = tk.Frame(card, bg=self.COR_CARD, padx=15, pady=10)
        acoes.pack(fill="x")
        for col in range(3):
            acoes.grid_columnconfigure(col, weight=1, uniform="acoes")

        box_relatorio = tk.LabelFrame(
            card,
            text="Relatório Bancário Geral",
            font=("Arial", 9, "bold"),
            bg=self.COR_CARD,
            fg=self.COR_CABECALHO,
            padx=10,
            pady=10,
        )
        box_relatorio.pack(fill="both", expand=True, padx=18, pady=(4, 16))

        scroll_rel = tk.Scrollbar(
            box_relatorio,
            orient="vertical",
            bg=self.COR_BOTAO_SEC,
            troughcolor=self.COR_FUNDO,
            activebackground=self.COR_PRIMARIA,
            highlightthickness=0,
        )
        scroll_rel.pack(side="right", fill="y")

        texto_relatorio = tk.Text(
            box_relatorio,
            height=15,
            state="disabled",
            font=("Consolas", 9),
            bg=self.COR_INPUT,
            fg=self.COR_TEXTO,
            selectbackground=self.COR_PRIMARIA,
            selectforeground=self.COR_BRANCO,
            relief="flat",
            yscrollcommand=scroll_rel.set,
        )
        texto_relatorio.pack(side="left", fill="both", expand=True)
        scroll_rel.config(command=texto_relatorio.yview)

        def atualizar_relatorio() -> None:
            try:
                conteudo = self._controladora.gerar_relatorio(gerente.cpf.numero)
            except ErroBanco as erro:
                messagebox.showerror("Erro", str(erro), parent=self._root)
                return
            texto_relatorio.config(state="normal")
            texto_relatorio.delete("1.0", tk.END)
            texto_relatorio.insert(tk.END, conteudo)
            texto_relatorio.config(state="disabled")

        estilo_btn = {
            "font": ("Arial", 9, "bold"),
            "bg": self.COR_BOTAO_SEC,
            "fg": self.COR_CABECALHO,
            "activebackground": self.COR_SOMBRA,
            "activeforeground": self.COR_CABECALHO,
            "relief": "flat",
            "cursor": "hand2",
        }

        tk.Button(
            acoes,
            text="1. Cadastrar Novo Cliente",
            **estilo_btn,
            command=lambda: self._tela_cadastro_usuario(eh_gerente=False, gerente=gerente),
        ).grid(row=0, column=0, padx=6, pady=5, ipady=5, sticky="ew")

        tk.Button(
            acoes,
            text="2. Abrir Conta para Cliente",
            **estilo_btn,
            command=lambda: self._janela_abrir_conta(gerente, atualizar_relatorio),
        ).grid(row=0, column=1, padx=6, pady=5, ipady=5, sticky="ew")

        tk.Button(
            acoes,
            text="3. Encerrar Conta",
            **estilo_btn,
            command=lambda: self._janela_encerrar_conta(gerente, atualizar_relatorio),
        ).grid(row=0, column=2, padx=6, pady=5, ipady=5, sticky="ew")

        tk.Button(
            acoes,
            text="4. Atualizar Relatório",
            **estilo_btn,
            command=atualizar_relatorio,
        ).grid(row=1, column=0, padx=6, pady=5, ipady=5, sticky="ew")

        tk.Button(
            acoes,
            text="5. Remover Cliente",
            **estilo_btn,
            command=lambda: self._janela_remover_cliente(gerente, atualizar_relatorio),
        ).grid(row=1, column=1, padx=6, pady=5, ipady=5, sticky="ew")

        tk.Button(
            acoes,
            text="6. Cadastrar Novo Gerente",
            **estilo_btn,
            command=lambda: self._tela_cadastro_usuario(eh_gerente=True, gerente=gerente),
        ).grid(row=1, column=2, padx=6, pady=5, ipady=5, sticky="ew")

        atualizar_relatorio()

    def _janela_abrir_conta(
        self, gerente: Gerente, on_atualizar: Callable[[], None]
    ) -> None:
        pop = self._criar_popup_modal("Abrir Nova Conta", largura=380, altura=295)
        card = self._criar_card_flutuante(largura=330, altura=250, pai=pop)

        tk.Label(
            card, text="CPF do cliente titular:", bg=self.COR_CARD,
            fg=self.COR_TEXTO, font=("Arial", 9, "bold"),
        ).pack(pady=(16, 2))
        ent_cpf = tk.Entry(
            card, width=30, bg=self.COR_INPUT, fg=self.COR_TEXTO,
            insertbackground=self.COR_TEXTO, relief="flat",
            highlightthickness=1, highlightbackground=self.COR_SOMBRA,
            highlightcolor=self.COR_PRIMARIA,
        )
        ent_cpf.pack(ipady=3)
        ent_cpf.focus()

        tk.Label(
            card, text="Número/ID da nova conta (ex: 1001-X):", bg=self.COR_CARD,
            fg=self.COR_TEXTO, font=("Arial", 9, "bold"),
        ).pack(pady=(10, 2))
        ent_id = tk.Entry(
            card, width=30, bg=self.COR_INPUT, fg=self.COR_TEXTO,
            insertbackground=self.COR_TEXTO, relief="flat",
            highlightthickness=1, highlightbackground=self.COR_SOMBRA,
            highlightcolor=self.COR_PRIMARIA,
        )
        ent_id.pack(ipady=3)

        tk.Label(
            card, text="Tipo de Conta:", bg=self.COR_CARD,
            fg=self.COR_TEXTO, font=("Arial", 9, "bold"),
        ).pack(pady=(10, 2))
        combo_tipo = ttk.Combobox(card, values=["corrente", "poupanca"], state="readonly", width=27)
        combo_tipo.set("corrente")
        combo_tipo.pack()

        def confirmar(_event=None):
            cpf_str = ent_cpf.get().strip()
            if not cpf_str:
                messagebox.showwarning("Aviso", "Informe o CPF do cliente.", parent=pop)
                return

            id_conta = ent_id.get().strip()
            tipo_str = combo_tipo.get()
            try:
                nova_conta = self._controladora.abrir_conta(
                    gerente.cpf.numero, cpf_str, id_conta, tipo_str
                )
            except ErroBanco as erro:
                messagebox.showerror("Erro", str(erro), parent=pop)
                return

            self._salvar_dados(parent=pop)
            pop.destroy()
            on_atualizar()
            messagebox.showinfo(
                "Sucesso",
                f"Conta {nova_conta.id} ({nova_conta.tipo}) aberta para {nova_conta.titular.nome}!",
                parent=self._root,
            )

        ent_cpf.bind("<Return>", lambda _event: ent_id.focus())
        ent_id.bind("<Return>", confirmar)

        tk.Button(
            card,
            text="Abrir Conta",
            font=("Arial", 10, "bold"),
            width=18,
            bg=self.COR_PRIMARIA,
            fg=self.COR_BRANCO,
            activebackground=self.COR_PRIMARIA_HOVER,
            activeforeground=self.COR_BRANCO,
            relief="flat",
            cursor="hand2",
            command=confirmar,
        ).pack(pady=16, ipady=3)

    def _janela_encerrar_conta(
        self, gerente: Gerente, on_atualizar: Callable[[], None]
    ) -> None:
        pop = self._criar_popup_modal("Encerrar Conta Bancária", largura=360, altura=205)
        card = self._criar_card_flutuante(largura=310, altura=160, pai=pop)

        tk.Label(
            card, text="ID da conta a ser encerrada:", bg=self.COR_CARD,
            fg=self.COR_TEXTO, font=("Arial", 9, "bold"),
        ).pack(pady=(22, 6))
        ent_id = tk.Entry(
            card, width=28, bg=self.COR_INPUT, fg=self.COR_TEXTO,
            insertbackground=self.COR_TEXTO, relief="flat",
            highlightthickness=1, highlightbackground=self.COR_SOMBRA,
            highlightcolor=self.COR_PRIMARIA,
        )
        ent_id.pack(ipady=3)
        ent_id.focus()

        def confirmar(_event=None):
            id_conta = ent_id.get().strip()
            if not id_conta:
                messagebox.showwarning("Aviso", "Informe o ID da conta.", parent=pop)
                return

            try:
                conta = self._controladora.buscar_conta(id_conta)
            except ErroBanco as erro:
                messagebox.showerror("Erro", str(erro), parent=pop)
                return

            if not messagebox.askyesno(
                "Confirmar Encerramento",
                f"Encerrar a conta {conta.id} ({conta.tipo}) de {conta.titular.nome}?",
                parent=pop,
            ):
                return

            try:
                self._controladora.encerrar_conta(gerente.cpf.numero, conta.id)
            except ErroBanco as erro:
                messagebox.showerror("Erro", str(erro), parent=pop)
                return

            self._salvar_dados(parent=pop)
            pop.destroy()
            on_atualizar()
            messagebox.showinfo(
                "Sucesso",
                f"Conta {conta.id} encerrada com sucesso!",
                parent=self._root,
            )

        ent_id.bind("<Return>", confirmar)

        tk.Button(
            card,
            text="Encerrar Conta",
            font=("Arial", 10, "bold"),
            width=18,
            bg=self.COR_CABECALHO,
            fg=self.COR_BRANCO,
            activebackground=self.COR_CABECALHO_HOVER,
            activeforeground=self.COR_BRANCO,
            relief="flat",
            cursor="hand2",
            command=confirmar,
        ).pack(pady=16, ipady=3)

    def _janela_remover_cliente(
        self, gerente: Gerente, on_atualizar: Callable[[], None]
    ) -> None:
        pop = self._criar_popup_modal("Remover Cliente", largura=360, altura=205)
        card = self._criar_card_flutuante(largura=310, altura=160, pai=pop)

        tk.Label(
            card, text="CPF do cliente a remover:", bg=self.COR_CARD,
            fg=self.COR_TEXTO, font=("Arial", 9, "bold"),
        ).pack(pady=(22, 6))
        ent_cpf = tk.Entry(
            card, width=28, bg=self.COR_INPUT, fg=self.COR_TEXTO,
            insertbackground=self.COR_TEXTO, relief="flat",
            highlightthickness=1, highlightbackground=self.COR_SOMBRA,
            highlightcolor=self.COR_PRIMARIA,
        )
        ent_cpf.pack(ipady=3)
        ent_cpf.focus()

        def confirmar(_event=None):
            cpf_str = ent_cpf.get().strip()
            if not cpf_str:
                messagebox.showwarning("Aviso", "Informe o CPF do cliente.", parent=pop)
                return

            try:
                cliente = self._controladora.buscar_cliente(cpf_str)
            except ErroBanco as erro:
                messagebox.showerror("Erro", str(erro), parent=pop)
                return

            if not messagebox.askyesno(
                "Confirmar Remoção",
                f"Remover {cliente.nome} e todas as suas contas?",
                parent=pop,
            ):
                return

            try:
                self._controladora.remover_cliente(gerente.cpf.numero, cliente.cpf.numero)
            except ErroBanco as erro:
                messagebox.showerror("Erro", str(erro), parent=pop)
                return

            self._salvar_dados(parent=pop)
            pop.destroy()
            on_atualizar()
            messagebox.showinfo(
                "Sucesso",
                f"Cliente {cliente.nome} removido com sucesso!",
                parent=self._root,
            )

        ent_cpf.bind("<Return>", confirmar)

        tk.Button(
            card,
            text="Remover Cliente",
            font=("Arial", 10, "bold"),
            width=18,
            bg=self.COR_CABECALHO,
            fg=self.COR_BRANCO,
            activebackground=self.COR_CABECALHO_HOVER,
            activeforeground=self.COR_BRANCO,
            relief="flat",
            cursor="hand2",
            command=confirmar,
        ).pack(pady=16, ipady=3)
