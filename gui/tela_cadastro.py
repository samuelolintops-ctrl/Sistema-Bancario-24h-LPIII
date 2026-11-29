from typing import Optional
import tkinter as tk
from tkinter import messagebox

from classes_banco import Gerente
from controladora import ErroBanco


class TelaCadastroMixin:
    '''
    Tela de cadastro de cliente e de gerente.
    '''

    def _tela_cadastro_usuario(
        self,
        eh_gerente: bool,
        gerente: Optional[Gerente] = None,
    ) -> None:
        if not eh_gerente and not isinstance(gerente, Gerente):
            messagebox.showerror(
                "Acesso Negado",
                "Apenas um gerente autenticado pode cadastrar clientes.",
                parent=self._root,
            )
            self._tela_menu_inicial()
            return

        if eh_gerente and gerente is not None and not isinstance(gerente, Gerente):
            messagebox.showerror(
                "Acesso Negado",
                "Apenas um gerente autenticado pode cadastrar outro gerente.",
                parent=self._root,
            )
            self._tela_menu_inicial()
            return

        if eh_gerente and gerente is None and self._controladora.existe_gerente():
            messagebox.showerror(
                "Acesso Negado",
                "Já existe gerente cadastrado. Faça login como gerente para cadastrar outro.",
                parent=self._root,
            )
            self._tela_menu_inicial()
            return

        self._limpar_tela()
        titulo = (
            "CADASTRAR NOVO GERENTE"
            if eh_gerente and gerente is not None
            else ("CADASTRO DO PRIMEIRO GERENTE" if eh_gerente else "CADASTRAR NOVO CLIENTE")
        )

        card = self._criar_card_flutuante(largura=680, altura=540)
        tk.Frame(card, bg=self.COR_CABECALHO, height=8).pack(fill="x")
        tk.Frame(card, bg=self.COR_PRIMARIA, height=3).pack(fill="x")

        tk.Label(
            card,
            text=titulo,
            font=("Arial", 14, "bold"),
            bg=self.COR_CARD,
            fg=self.COR_CABECALHO,
        ).pack(pady=(12, 6))

        container = tk.Frame(card, bg=self.COR_CARD)
        container.pack(padx=20, pady=2)

        col_pessoal = tk.LabelFrame(
            container,
            text="Dados Pessoais",
            font=("Arial", 9, "bold"),
            bg=self.COR_CARD,
            fg=self.COR_PRIMARIA,
            padx=12,
            pady=6,
        )
        col_pessoal.grid(row=0, column=0, padx=10, sticky="n")

        campos_pessoais: dict[str, tk.Entry] = {}
        lista_pessoal = [
            ("nome", "Nome completo:"),
            ("cpf", "CPF (11 dígitos):"),
            ("email", "E-mail:"),
            ("nascimento", "Data de nascimento (DD/MM/AAAA):"),
            ("senha", "Senha (mín. 3 caracteres):"),
        ]
        if eh_gerente:
            lista_pessoal.insert(4, ("matricula", "Matrícula funcional:"))

        for chave, rotulo in lista_pessoal:
            tk.Label(
                col_pessoal,
                text=rotulo,
                bg=self.COR_CARD,
                fg=self.COR_TEXTO,
                font=("Arial", 9),
            ).pack(anchor="w")
            ent = tk.Entry(
                col_pessoal,
                width=32,
                bg=self.COR_INPUT,
                fg=self.COR_TEXTO,
                insertbackground=self.COR_TEXTO,
                relief="flat",
                highlightthickness=1,
                highlightbackground=self.COR_SOMBRA,
                highlightcolor=self.COR_PRIMARIA,
                show="*" if chave == "senha" else "",
            )
            ent.pack(ipady=3, pady=(1, 4))
            campos_pessoais[chave] = ent

        campos_pessoais["nome"].focus()

        col_end = tk.LabelFrame(
            container,
            text="Dados de Endereço",
            font=("Arial", 9, "bold"),
            bg=self.COR_CARD,
            fg=self.COR_PRIMARIA,
            padx=12,
            pady=6,
        )
        col_end.grid(row=0, column=1, padx=10, sticky="n")

        campos_end: dict[str, tk.Entry] = {}
        lista_end = [
            ("rua", "Rua/Logradouro:"),
            ("numero", "Número (ou 'S/N'):"),
            ("bairro", "Bairro:"),
            ("cidade", "Cidade:"),
            ("estado", "Estado (UF - 2 letras):"),
            ("cep", "CEP (8 dígitos):"),
        ]
        for chave, rotulo in lista_end:
            tk.Label(
                col_end,
                text=rotulo,
                bg=self.COR_CARD,
                fg=self.COR_TEXTO,
                font=("Arial", 9),
            ).pack(anchor="w")
            ent = tk.Entry(
                col_end,
                width=32,
                bg=self.COR_INPUT,
                fg=self.COR_TEXTO,
                insertbackground=self.COR_TEXTO,
                relief="flat",
                highlightthickness=1,
                highlightbackground=self.COR_SOMBRA,
                highlightcolor=self.COR_PRIMARIA,
            )
            ent.pack(ipady=3, pady=(1, 4))
            campos_end[chave] = ent

        def salvar():
            dados_p = {k: v.get().strip() for k, v in campos_pessoais.items()}
            dados_e = {k: v.get().strip() for k, v in campos_end.items()}

            try:
                if eh_gerente:
                    novo_gerente = self._controladora.cadastrar_gerente(
                        gerente.cpf.numero if gerente is not None else None,
                        nome=dados_p["nome"],
                        cpf=dados_p["cpf"],
                        email=dados_p["email"],
                        data_nascimento=dados_p["nascimento"],
                        senha=dados_p["senha"],
                        matricula=dados_p["matricula"],
                        **dados_e,
                    )
                    self._salvar_dados()
                    messagebox.showinfo(
                        "Sucesso",
                        f"Gerente {novo_gerente.nome} cadastrado com sucesso!",
                        parent=self._root,
                    )
                    if gerente is not None:
                        self._menu_gerente(gerente)
                    else:
                        self._tela_menu_inicial()
                else:
                    if gerente is None:
                        self._tela_menu_inicial()
                        return
                    novo_cliente = self._controladora.cadastrar_cliente(
                        gerente.cpf.numero,
                        nome=dados_p["nome"],
                        cpf=dados_p["cpf"],
                        email=dados_p["email"],
                        data_nascimento=dados_p["nascimento"],
                        senha=dados_p["senha"],
                        **dados_e,
                    )
                    self._salvar_dados()
                    messagebox.showinfo(
                        "Sucesso",
                        f"Cliente {novo_cliente.nome} cadastrado com sucesso!",
                        parent=self._root,
                    )
                    self._menu_gerente(gerente)
            except ErroBanco as erro:
                messagebox.showerror("Dados Inválidos", str(erro), parent=self._root)

        botoes = tk.Frame(card, bg=self.COR_CARD)
        botoes.pack(pady=10)
        voltar_cmd = (
            (lambda: self._menu_gerente(gerente))
            if gerente is not None
            else self._tela_menu_inicial
        )

        tk.Button(
            botoes,
            text="Salvar Cadastro",
            font=("Arial", 10, "bold"),
            width=18,
            bg=self.COR_PRIMARIA,
            fg=self.COR_BRANCO,
            activebackground=self.COR_PRIMARIA_HOVER,
            activeforeground=self.COR_BRANCO,
            relief="flat",
            cursor="hand2",
            command=salvar,
        ).grid(row=0, column=0, padx=8, ipady=4)

        tk.Button(
            botoes,
            text="Voltar",
            font=("Arial", 10, "bold"),
            width=18,
            bg=self.COR_BOTAO_SEC,
            fg=self.COR_CABECALHO,
            activebackground=self.COR_SOMBRA,
            activeforeground=self.COR_CABECALHO,
            relief="flat",
            cursor="hand2",
            command=voltar_cmd,
        ).grid(row=0, column=1, padx=8, ipady=4)
