import math
from typing import Optional
import tkinter as tk
from tkinter import ttk, messagebox

from classes_banco import (
    Cliente,
    Conta,
    ContaCorrente,
    ContaPoupanca,
    Saque,
    Deposito,
    Transferencia,
)


class AreaClienteMixin:
    '''
    Área do cliente: seleção de conta, depósito, saque, transferência, extrato e rendimento.
    '''
    # =========================================================================
    # FLUXO DO CLIENTE
    # =========================================================================

    def _menu_cliente(self, cliente: Cliente) -> None:
        self._limpar_tela()
        contas = cliente.listar_contas()

        self._criar_cabecalho(f"ÁREA DO CLIENTE: {cliente.nome} (CPF: {cliente.cpf})")

        if not contas:
            card_vazio = self._criar_card_flutuante(largura=460, altura=200)
            tk.Label(
                card_vazio,
                text="Você ainda não possui contas abertas.\nSolicite a abertura de conta a um gerente.",
                font=("Arial", 11),
                bg=self.COR_CARD,
                fg=self.COR_TEXTO,
            ).pack(expand=True)
            return

        card = tk.Frame(
            self._root,
            bg=self.COR_CARD,
            highlightbackground=self.COR_BORDA,
            highlightthickness=1,
        )
        card.pack(fill="both", expand=True, padx=20, pady=16)

        frame_conta = tk.LabelFrame(
            card,
            text="Conta Selecionada",
            font=("Arial", 9, "bold"),
            bg=self.COR_CARD,
            fg=self.COR_CABECALHO,
            padx=15,
            pady=10,
        )
        frame_conta.pack(fill="x", padx=18, pady=(14, 8))

        opcoes_contas = [f"[{c.id}] {c.tipo}" for c in contas]
        combo_contas = ttk.Combobox(frame_conta, values=opcoes_contas, state="readonly", width=26)
        combo_contas.current(0)
        combo_contas.pack(side="left", padx=(0, 18))

        lbl_saldo = tk.Label(
            frame_conta,
            text="",
            font=("Arial", 11, "bold"),
            bg=self.COR_CARD,
            fg=self.COR_PRIMARIA,
        )
        lbl_saldo.pack(side="left")

        frame_ops = tk.Frame(card, bg=self.COR_CARD, padx=18, pady=6)
        frame_ops.pack(fill="x")

        frame_extrato = tk.LabelFrame(
            card,
            text="Extrato Bancário",
            font=("Arial", 9, "bold"),
            bg=self.COR_CARD,
            fg=self.COR_CABECALHO,
            padx=10,
            pady=10,
        )
        frame_extrato.pack(fill="both", expand=True, padx=18, pady=(8, 16))

        scroll_ext = tk.Scrollbar(
            frame_extrato,
            orient="vertical",
            bg=self.COR_BOTAO_SEC,
            troughcolor=self.COR_FUNDO,
            activebackground=self.COR_PRIMARIA,
            highlightthickness=0,
        )
        scroll_ext.pack(side="right", fill="y")

        texto_extrato = tk.Text(
            frame_extrato,
            height=13,
            state="disabled",
            font=("Consolas", 9),
            bg=self.COR_INPUT,
            fg=self.COR_TEXTO,
            selectbackground=self.COR_PRIMARIA,
            selectforeground=self.COR_BRANCO,
            relief="flat",
            yscrollcommand=scroll_ext.set,
        )
        texto_extrato.pack(side="left", fill="both", expand=True)
        scroll_ext.config(command=texto_extrato.yview)

        def obter_conta_ativa() -> Optional[Conta]:
            idx = combo_contas.current()
            if 0 <= idx < len(contas):
                return contas[idx]
            return None

        def atualizar_tela_conta(_event=None) -> None:
            conta = obter_conta_ativa()
            if conta is None:
                return
            extra = (
                f" | Limite Cheque Esp.: R$ {conta.limite_cheque_especial:.2f}"
                if isinstance(conta, ContaCorrente)
                else ""
            )
            lbl_saldo.config(text=f"Saldo: R$ {conta.saldo:.2f}{extra}")

            if isinstance(conta, ContaPoupanca):
                btn_rendimento.grid(row=0, column=3, padx=5, ipady=4)
            else:
                btn_rendimento.grid_forget()

            relatorio = conta.gerar_extrato()
            texto_extrato.config(state="normal")
            texto_extrato.delete("1.0", tk.END)
            if relatorio:
                texto_extrato.insert(tk.END, "\n".join(relatorio))
            else:
                texto_extrato.insert(tk.END, "Nenhuma movimentação registrada.")
            texto_extrato.config(state="disabled")

        def aplicar_rendimento_poupanca() -> None:
            conta = obter_conta_ativa()
            if not isinstance(conta, ContaPoupanca):
                return
            ganho = conta.aplicar_rendimento()
            if ganho > 0:
                self._salvar_dados()
                atualizar_tela_conta()
                messagebox.showinfo(
                    "Rendimento Aplicado",
                    f"Rendimento de R$ {ganho:.2f} aplicado!\nNovo saldo: R$ {conta.saldo:.2f}",
                    parent=self._root,
                )
            else:
                messagebox.showinfo(
                    "Rendimento Não Aplicado",
                    "É necessário saldo positivo suficiente na poupança para gerar rendimento.",
                    parent=self._root,
                )

        btn_rendimento = tk.Button(
            frame_ops,
            text="Aplicar Rendimento",
            font=("Arial", 9, "bold"),
            width=18,
            bg=self.COR_BOTAO_SEC,
            fg=self.COR_CABECALHO,
            activebackground=self.COR_SOMBRA,
            activeforeground=self.COR_CABECALHO,
            relief="flat",
            cursor="hand2",
            command=aplicar_rendimento_poupanca,
        )

        combo_contas.bind("<<ComboboxSelected>>", atualizar_tela_conta)

        def janela_operacao(tipo_op: str) -> None:
            conta_atual = obter_conta_ativa()
            if conta_atual is None:
                return

            altura_pop = 250 if tipo_op == "Transferência" else 200
            pop = self._criar_popup_modal(
                f"{tipo_op} - Conta {conta_atual.id}", largura=360, altura=altura_pop
            )
            card_op = self._criar_card_flutuante(largura=310, altura=altura_pop - 40, pai=pop)

            ent_destino: Optional[tk.Entry] = None
            if tipo_op == "Transferência":
                tk.Label(
                    card_op, text="ID da conta de destino:", bg=self.COR_CARD,
                    fg=self.COR_TEXTO, font=("Arial", 9, "bold"),
                ).pack(pady=(14, 2))
                ent_destino = tk.Entry(
                    card_op, width=26, bg=self.COR_INPUT, fg=self.COR_TEXTO,
                    insertbackground=self.COR_TEXTO, relief="flat",
                    highlightthickness=1, highlightbackground=self.COR_SOMBRA,
                    highlightcolor=self.COR_PRIMARIA,
                )
                ent_destino.pack(ipady=3)

            tk.Label(
                card_op, text="Valor (R$):", bg=self.COR_CARD,
                fg=self.COR_TEXTO, font=("Arial", 9, "bold"),
            ).pack(pady=(14, 2))
            ent_valor = tk.Entry(
                card_op, width=26, bg=self.COR_INPUT, fg=self.COR_TEXTO,
                insertbackground=self.COR_TEXTO, relief="flat",
                highlightthickness=1, highlightbackground=self.COR_SOMBRA,
                highlightcolor=self.COR_PRIMARIA,
            )
            ent_valor.pack(ipady=3)

            if ent_destino is not None:
                ent_destino.focus()
            else:
                ent_valor.focus()

            def executar(_event=None):
                try:
                    valor = float(ent_valor.get().strip().replace(",", "."))
                    if not math.isfinite(valor) or round(valor, 2) <= 0:
                        raise ValueError
                    valor = round(valor, 2)
                except ValueError:
                    messagebox.showerror(
                        "Erro",
                        "Digite um número positivo e finito válido (ex: 150.50).",
                        parent=pop,
                    )
                    return

                if tipo_op == "Depósito":
                    sucesso = cliente.realizar_operacao(conta_atual, Deposito(valor))
                elif tipo_op == "Saque":
                    sucesso = cliente.realizar_operacao(conta_atual, Saque(valor))
                elif tipo_op == "Transferência":
                    if ent_destino is None:
                        return
                    id_destino = ent_destino.get().strip()
                    if not id_destino:
                        messagebox.showwarning("Aviso", "Informe o ID da conta de destino.", parent=pop)
                        return
                    if id_destino == conta_atual.id:
                        messagebox.showerror(
                            "Erro",
                            "A conta de destino não pode ser a mesma de origem.",
                            parent=pop,
                        )
                        return
                    conta_destino = self._banco.buscar_conta(id_destino)
                    if conta_destino is None:
                        messagebox.showerror("Erro", "Conta de destino não encontrada.", parent=pop)
                        return
                    sucesso = cliente.realizar_operacao(
                        conta_atual, Transferencia(valor, conta_destino)
                    )
                else:
                    return

                if sucesso:
                    self._salvar_dados(parent=pop)
                    pop.destroy()
                    atualizar_tela_conta()
                    messagebox.showinfo(
                        "Sucesso",
                        f"{tipo_op} de R$ {valor:.2f} realizado com sucesso!",
                        parent=self._root,
                    )
                else:
                    messagebox.showerror(
                        "Operação Recusada",
                        "Verifique saldo disponível, limite ou quantidade de saques diários.",
                        parent=pop,
                    )

            if ent_destino is not None:
                ent_destino.bind("<Return>", lambda _event: ent_valor.focus())
            ent_valor.bind("<Return>", executar)

            tk.Button(
                card_op,
                text="Confirmar",
                font=("Arial", 10, "bold"),
                width=16,
                bg=self.COR_PRIMARIA,
                fg=self.COR_BRANCO,
                activebackground=self.COR_PRIMARIA_HOVER,
                activeforeground=self.COR_BRANCO,
                relief="flat",
                cursor="hand2",
                command=executar,
            ).pack(pady=15, ipady=3)

        tk.Button(
            frame_ops,
            text="Depositar",
            font=("Arial", 9, "bold"),
            width=16,
            bg=self.COR_PRIMARIA,
            fg=self.COR_BRANCO,
            activebackground=self.COR_PRIMARIA_HOVER,
            activeforeground=self.COR_BRANCO,
            relief="flat",
            cursor="hand2",
            command=lambda: janela_operacao("Depósito"),
        ).grid(row=0, column=0, padx=5, ipady=4)

        tk.Button(
            frame_ops,
            text="Sacar",
            font=("Arial", 9, "bold"),
            width=16,
            bg=self.COR_PRIMARIA,
            fg=self.COR_BRANCO,
            activebackground=self.COR_PRIMARIA_HOVER,
            activeforeground=self.COR_BRANCO,
            relief="flat",
            cursor="hand2",
            command=lambda: janela_operacao("Saque"),
        ).grid(row=0, column=1, padx=5, ipady=4)

        tk.Button(
            frame_ops,
            text="Transferir",
            font=("Arial", 9, "bold"),
            width=16,
            bg=self.COR_PRIMARIA,
            fg=self.COR_BRANCO,
            activebackground=self.COR_PRIMARIA_HOVER,
            activeforeground=self.COR_BRANCO,
            relief="flat",
            cursor="hand2",
            command=lambda: janela_operacao("Transferência"),
        ).grid(row=0, column=2, padx=5, ipady=4)

        atualizar_tela_conta()