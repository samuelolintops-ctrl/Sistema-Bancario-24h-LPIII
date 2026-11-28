import math
import re
from datetime import datetime
from typing import Callable, Optional
import tkinter as tk
from tkinter import ttk, messagebox

from classes_banco import (
    Banco,
    CPF,
    Endereco,
    Cliente,
    Gerente,
    Conta,
    ContaCorrente,
    ContaPoupanca,
    Saque,
    Deposito,
    Transferencia,
)
from persistencia import PersistenciaBanco


class SistemaGUI:
    # Paleta inspirada na identidade visual do Grêmio (azul celeste/royal, azul-marinho, branco e preto)
    COR_FUNDO = "#E6F4FA"
    COR_SOMBRA = "#B3DFF5"
    COR_CARD = "#FFFFFF"
    COR_BORDA = "#7CC4EC"
    COR_INPUT = "#F4F9FD"
    COR_PRIMARIA = "#0D80BF"
    COR_PRIMARIA_HOVER = "#095E8F"
    COR_CABECALHO = "#0A2540"
    COR_CABECALHO_HOVER = "#06182B"
    COR_BOTAO_SEC = "#E8F4FC"
    COR_TEXTO = "#0B0F14"
    COR_SUBTEXTO = "#4B5563"
    COR_BRANCO = "#FFFFFF"

    def __init__(self, banco: Banco, persistencia: PersistenciaBanco):
        self.__banco: Banco = banco
        self.__persistencia: PersistenciaBanco = persistencia
        self.__usuario_logado: Optional[Cliente | Gerente] = None
        self.__root: Optional[tk.Tk] = None

    def iniciar(self) -> None:
        self.__root = tk.Tk()
        self.__root.title(f"{self.__banco.nome_do_banco} - Sistema Bancário 24h")
        self.__root.geometry("780x590")
        self.__root.resizable(False, False)
        self.__root.configure(bg=self.COR_FUNDO)
        self.__root.protocol("WM_DELETE_WINDOW", self.__sair_sistema)

        self.__configurar_estilos_ttk()
        self.__tela_menu_inicial()
        self.__root.mainloop()

    def __configurar_estilos_ttk(self) -> None:
        style = ttk.Style(self.__root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(
            "TCombobox",
            fieldbackground=self.COR_INPUT,
            background=self.COR_BOTAO_SEC,
            foreground=self.COR_TEXTO,
            bordercolor=self.COR_BORDA,
            arrowcolor=self.COR_CABECALHO,
            selectbackground=self.COR_PRIMARIA,
            selectforeground=self.COR_BRANCO,
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", self.COR_INPUT)],
            foreground=[("readonly", self.COR_TEXTO)],
            selectbackground=[("readonly", self.COR_PRIMARIA)],
            selectforeground=[("readonly", self.COR_BRANCO)],
        )
        if self.__root is not None:
            self.__root.option_add("*TCombobox*Listbox.background", self.COR_CARD)
            self.__root.option_add("*TCombobox*Listbox.foreground", self.COR_TEXTO)
            self.__root.option_add("*TCombobox*Listbox.selectBackground", self.COR_PRIMARIA)
            self.__root.option_add("*TCombobox*Listbox.selectForeground", self.COR_BRANCO)
            self.__root.option_add("*Entry.selectBackground", self.COR_PRIMARIA)
            self.__root.option_add("*Entry.selectForeground", self.COR_BRANCO)
            self.__root.option_add("*Text.selectBackground", self.COR_PRIMARIA)
            self.__root.option_add("*Text.selectForeground", self.COR_BRANCO)

    def __limpar_tela(self) -> None:
        if self.__root is None:
            return
        for widget in self.__root.winfo_children():
            widget.destroy()

    def __salvar_dados(self, parent: Optional[tk.Misc] = None) -> bool:
        if self.__persistencia.salvar(self.__banco):
            return True
        messagebox.showwarning(
            "Aviso de Persistência",
            "A operação foi concluída em memória, mas não foi possível salvar no disco.",
            parent=parent or self.__root,
        )
        return False

    def __sair_sistema(self) -> None:
        self.__salvar_dados()
        if self.__root is not None:
            self.__root.destroy()

    def __criar_card_flutuante(
        self, largura: int, altura: int, pai: Optional[tk.Misc] = None
    ) -> tk.Frame:
        container = pai if pai is not None else self.__root
        sombra = tk.Frame(
            container,
            bg=self.COR_SOMBRA,
            width=largura,
            height=altura,
        )
        sombra.place(relx=0.5, rely=0.5, x=6, y=6, anchor="center")

        card = tk.Frame(
            container,
            bg=self.COR_CARD,
            width=largura,
            height=altura,
            highlightbackground=self.COR_BORDA,
            highlightthickness=1,
        )
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)
        return card

    def __criar_popup_modal(self, titulo: str, largura: int, altura: int) -> tk.Toplevel:
        pop = tk.Toplevel(self.__root)
        pop.title(titulo)
        pop.geometry(f"{largura}x{altura}")
        pop.resizable(False, False)
        pop.configure(bg=self.COR_FUNDO)
        if self.__root is not None:
            pop.transient(self.__root)
        pop.grab_set()
        pop.focus_force()
        pop.bind("<Escape>", lambda _event: pop.destroy())
        return pop

    def __criar_cabecalho(self, texto: str) -> None:
        topo = tk.Frame(self.__root, bg=self.COR_CABECALHO, padx=20, pady=12)
        topo.pack(fill="x")
        tk.Label(
            topo,
            text=texto,
            font=("Arial", 11, "bold"),
            bg=self.COR_CABECALHO,
            fg=self.COR_BRANCO,
        ).pack(side="left")

        tk.Button(
            topo,
            text="Desconectar (Logout)",
            font=("Arial", 9, "bold"),
            bg=self.COR_BRANCO,
            fg=self.COR_CABECALHO,
            activebackground=self.COR_BOTAO_SEC,
            activeforeground=self.COR_CABECALHO,
            relief="flat",
            cursor="hand2",
            command=self.__tela_menu_inicial,
        ).pack(side="right")

        # Faixa de destaque em azul celeste/royal (identidade tricolor)
        tk.Frame(self.__root, bg=self.COR_PRIMARIA, height=4).pack(fill="x")

    # =========================================================================
    # VALIDAÇÕES DE CADASTRO
    # =========================================================================

    def __validar_formulario_usuario(
        self,
        dados_p: dict,
        dados_e: dict,
        eh_gerente: bool,
    ) -> tuple[bool, str, Optional[CPF], Optional[Endereco]]:
        if len(dados_p["nome"]) < 3:
            return False, "O nome completo deve ter pelo menos 3 caracteres.", None, None

        cpf_obj = CPF(dados_p["cpf"])
        if not cpf_obj.validar():
            return False, "CPF inválido! Verifique os 11 dígitos.", None, None

        ja_existe = (
            self.__banco.buscar_gerente(cpf_obj.numero) is not None
            if eh_gerente
            else self.__banco.buscar_cliente(cpf_obj.numero) is not None
        )
        if ja_existe:
            perfil = "gerente" if eh_gerente else "cliente"
            return False, f"Já existe um {perfil} cadastrado com este CPF.", None, None

        if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w{2,}$", dados_p["email"]):
            return False, "Formato de e-mail inválido (ex: nome@dominio.com).", None, None

        try:
            data_obj = datetime.strptime(dados_p["nascimento"], "%d/%m/%Y")
            if data_obj > datetime.now():
                return False, "A data de nascimento não pode ser no futuro.", None, None
        except ValueError:
            return False, "Data inválida! Use o formato DD/MM/AAAA.", None, None

        if eh_gerente and len(dados_p["matricula"]) < 2:
            return False, "A matrícula funcional deve ter pelo menos 2 caracteres.", None, None

        if len(dados_p["senha"]) < 3:
            return False, "A senha deve ter pelo menos 3 caracteres.", None, None

        if len(dados_e["rua"]) < 3:
            return False, "A rua/logradouro deve ter pelo menos 3 caracteres.", None, None

        if len(dados_e["numero"]) < 1:
            return False, "Informe o número do endereço (ou 'S/N').", None, None

        if len(dados_e["bairro"]) < 2:
            return False, "O bairro deve ter pelo menos 2 caracteres.", None, None

        if len(dados_e["cidade"]) < 2:
            return False, "A cidade deve ter pelo menos 2 caracteres.", None, None

        uf = dados_e["estado"].upper()
        if len(uf) != 2 or not uf.isalpha():
            return False, "UF inválida! Digite a sigla com 2 letras (ex: BA, SP, RJ).", None, None

        cep = re.sub(r"\D", "", dados_e["cep"])
        if len(cep) != 8:
            return False, "CEP inválido! Digite os 8 números do CEP.", None, None

        endereco_obj = Endereco(
            rua=dados_e["rua"],
            numero=dados_e["numero"],
            bairro=dados_e["bairro"],
            cidade=dados_e["cidade"],
            estado=uf,
            cep=cep,
        )
        return True, "", cpf_obj, endereco_obj

    # =========================================================================
    # MENU INICIAL E LOGIN
    # =========================================================================

    def __tela_menu_inicial(self) -> None:
        self.__limpar_tela()
        self.__usuario_logado = None

        sem_gerentes = len(self.__banco.gerentes) == 0
        altura_card = 360 if sem_gerentes else 310
        card = self.__criar_card_flutuante(largura=450, altura=altura_card)

        faixa = tk.Frame(card, bg=self.COR_CABECALHO, height=10)
        faixa.pack(fill="x")
        tk.Frame(card, bg=self.COR_PRIMARIA, height=4).pack(fill="x")

        tk.Label(
            card,
            text=f"BEM-VINDO AO\n{self.__banco.nome_do_banco.upper()}",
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
            command=self.__tela_login,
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
                command=lambda: self.__tela_cadastro_usuario(eh_gerente=True, gerente=None),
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
            command=self.__sair_sistema,
        ).pack(pady=(12, 0), ipady=4)

    def __tela_login(self) -> None:
        self.__limpar_tela()

        card = self.__criar_card_flutuante(largura=400, altura=395)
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
                messagebox.showwarning("Aviso", "Preencha CPF e senha.", parent=self.__root)
                return

            gerente = self.__banco.buscar_gerente(cpf_str)
            cliente = self.__banco.buscar_cliente(cpf_str)

            gerente_ok = gerente is not None and gerente.autenticar(senha)
            cliente_ok = cliente is not None and cliente.autenticar(senha)

            if not gerente_ok and not cliente_ok:
                messagebox.showerror("Erro", "CPF ou senha incorretos.", parent=self.__root)
                return

            if gerente_ok and cliente_ok and gerente is not None and cliente is not None:
                entrar_gerente = messagebox.askyesno(
                    "Escolher Perfil",
                    "Este CPF possui cadastro de Gerente e de Cliente.\n"
                    "Deseja acessar o Painel do Gerente?\n\n"
                    "(Clique em 'Não' para entrar na Área do Cliente)",
                    parent=self.__root,
                )
                if entrar_gerente:
                    self.__usuario_logado = gerente
                    self.__menu_gerente(gerente)
                else:
                    self.__usuario_logado = cliente
                    self.__menu_cliente(cliente)
            elif gerente_ok and gerente is not None:
                self.__usuario_logado = gerente
                self.__menu_gerente(gerente)
            elif cliente is not None:
                self.__usuario_logado = cliente
                self.__menu_cliente(cliente)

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
            command=self.__tela_menu_inicial,
        ).pack(fill="x", ipady=4)

    def __tela_cadastro_usuario(
        self,
        eh_gerente: bool,
        gerente: Optional[Gerente] = None,
    ) -> None:
        if not eh_gerente and not isinstance(gerente, Gerente):
            messagebox.showerror(
                "Acesso Negado",
                "Apenas um gerente autenticado pode cadastrar clientes.",
                parent=self.__root,
            )
            self.__tela_menu_inicial()
            return

        if eh_gerente and gerente is None and len(self.__banco.gerentes) > 0:
            messagebox.showerror(
                "Acesso Negado",
                "Já existe gerente cadastrado. Faça login como gerente para cadastrar outro.",
                parent=self.__root,
            )
            self.__tela_menu_inicial()
            return

        self.__limpar_tela()
        titulo = (
            "CADASTRAR NOVO GERENTE"
            if eh_gerente and gerente is not None
            else ("CADASTRO DO PRIMEIRO GERENTE" if eh_gerente else "CADASTRAR NOVO CLIENTE")
        )

        card = self.__criar_card_flutuante(largura=680, altura=525)
        tk.Frame(card, bg=self.COR_CABECALHO, height=8).pack(fill="x")
        tk.Frame(card, bg=self.COR_PRIMARIA, height=3).pack(fill="x")

        tk.Label(
            card,
            text=titulo,
            font=("Arial", 14, "bold"),
            bg=self.COR_CARD,
            fg=self.COR_CABECALHO,
        ).pack(pady=(14, 8))

        container = tk.Frame(card, bg=self.COR_CARD)
        container.pack(padx=20, pady=2)

        col_pessoal = tk.LabelFrame(
            container,
            text="Dados Pessoais",
            font=("Arial", 9, "bold"),
            bg=self.COR_CARD,
            fg=self.COR_PRIMARIA,
            padx=12,
            pady=8,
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
            ent.pack(ipady=3, pady=(1, 6))
            campos_pessoais[chave] = ent

        campos_pessoais["nome"].focus()

        col_end = tk.LabelFrame(
            container,
            text="Dados de Endereço",
            font=("Arial", 9, "bold"),
            bg=self.COR_CARD,
            fg=self.COR_PRIMARIA,
            padx=12,
            pady=8,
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
            ent.pack(ipady=3, pady=(1, 6))
            campos_end[chave] = ent

        def salvar():
            dados_p = {k: v.get().strip() for k, v in campos_pessoais.items()}
            dados_e = {k: v.get().strip() for k, v in campos_end.items()}

            valido, erro, cpf_obj, endereco_obj = self.__validar_formulario_usuario(
                dados_p, dados_e, eh_gerente
            )
            if not valido or cpf_obj is None or endereco_obj is None:
                messagebox.showerror("Dados Inválidos", erro, parent=self.__root)
                return

            if eh_gerente:
                novo_gerente = Gerente(
                    dados_p["nome"],
                    cpf_obj,
                    dados_p["email"],
                    dados_p["nascimento"],
                    dados_p["senha"],
                    endereco_obj,
                    dados_p["matricula"],
                )
                sucesso = (
                    gerente.cadastrar_gerente(self.__banco, novo_gerente)
                    if gerente is not None
                    else self.__banco.add_gerente(novo_gerente)
                )
                if sucesso:
                    self.__salvar_dados()
                    messagebox.showinfo(
                        "Sucesso",
                        f"Gerente {novo_gerente.nome} cadastrado com sucesso!",
                        parent=self.__root,
                    )
                    if gerente is not None:
                        self.__menu_gerente(gerente)
                    else:
                        self.__tela_menu_inicial()
                else:
                    messagebox.showerror("Erro", "Não foi possível cadastrar o gerente.", parent=self.__root)
            else:
                if gerente is None:
                    self.__tela_menu_inicial()
                    return
                novo_cliente = Cliente(
                    dados_p["nome"],
                    cpf_obj,
                    dados_p["email"],
                    dados_p["nascimento"],
                    dados_p["senha"],
                    endereco_obj,
                )
                if gerente.cadastrar_cliente(self.__banco, novo_cliente):
                    self.__salvar_dados()
                    messagebox.showinfo(
                        "Sucesso",
                        f"Cliente {novo_cliente.nome} cadastrado com sucesso!",
                        parent=self.__root,
                    )
                    self.__menu_gerente(gerente)
                else:
                    messagebox.showerror("Erro", "Falha ao cadastrar cliente.", parent=self.__root)

        botoes = tk.Frame(card, bg=self.COR_CARD)
        botoes.pack(pady=12)
        voltar_cmd = (
            (lambda: self.__menu_gerente(gerente))
            if gerente is not None
            else self.__tela_menu_inicial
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

    # =========================================================================
    # FLUXO DO GERENTE
    # =========================================================================

    def __menu_gerente(self, gerente: Gerente) -> None:
        self.__limpar_tela()
        self.__criar_cabecalho(
            f"PAINEL DO GERENTE: {gerente.nome} (Matrícula: {gerente.matricula})"
        )

        card = tk.Frame(
            self.__root,
            bg=self.COR_CARD,
            highlightbackground=self.COR_BORDA,
            highlightthickness=1,
        )
        card.pack(fill="both", expand=True, padx=20, pady=16)

        acoes = tk.Frame(card, bg=self.COR_CARD, padx=15, pady=10)
        acoes.pack(fill="x")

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
            conteudo = gerente.gerar_relatorio_bancario(self.__banco)
            texto_relatorio.config(state="normal")
            texto_relatorio.delete("1.0", tk.END)
            texto_relatorio.insert(tk.END, conteudo)
            texto_relatorio.config(state="disabled")

        estilo_btn = {
            "font": ("Arial", 9, "bold"),
            "width": 24,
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
            command=lambda: self.__tela_cadastro_usuario(eh_gerente=False, gerente=gerente),
        ).grid(row=0, column=0, padx=6, pady=5, ipady=5)

        tk.Button(
            acoes,
            text="2. Abrir Conta para Cliente",
            **estilo_btn,
            command=lambda: self.__janela_abrir_conta(gerente, atualizar_relatorio),
        ).grid(row=0, column=1, padx=6, pady=5, ipady=5)

        tk.Button(
            acoes,
            text="3. Encerrar Conta",
            **estilo_btn,
            command=lambda: self.__janela_encerrar_conta(gerente, atualizar_relatorio),
        ).grid(row=0, column=2, padx=6, pady=5, ipady=5)

        tk.Button(
            acoes,
            text="4. Atualizar Relatório",
            **estilo_btn,
            command=atualizar_relatorio,
        ).grid(row=1, column=0, padx=6, pady=5, ipady=5)

        tk.Button(
            acoes,
            text="5. Remover Cliente",
            **estilo_btn,
            command=lambda: self.__janela_remover_cliente(gerente, atualizar_relatorio),
        ).grid(row=1, column=1, padx=6, pady=5, ipady=5)

        tk.Button(
            acoes,
            text="6. Cadastrar Novo Gerente",
            **estilo_btn,
            command=lambda: self.__tela_cadastro_usuario(eh_gerente=True, gerente=gerente),
        ).grid(row=1, column=2, padx=6, pady=5, ipady=5)

        atualizar_relatorio()

    def __janela_abrir_conta(
        self, gerente: Gerente, on_atualizar: Callable[[], None]
    ) -> None:
        pop = self.__criar_popup_modal("Abrir Nova Conta", largura=380, altura=295)
        card = self.__criar_card_flutuante(largura=330, altura=250, pai=pop)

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

            cliente = self.__banco.buscar_cliente(cpf_str)
            if cliente is None:
                messagebox.showerror("Erro", "Cliente não encontrado com este CPF.", parent=pop)
                return

            id_conta = ent_id.get().strip()
            if len(id_conta) < 2:
                messagebox.showwarning("Aviso", "Informe um ID com pelo menos 2 caracteres.", parent=pop)
                return

            if self.__banco.buscar_conta(id_conta) is not None:
                messagebox.showerror("Erro", "Já existe uma conta com este ID.", parent=pop)
                return

            tipo_str = combo_tipo.get()
            nova_conta = gerente.abrir_conta(self.__banco, cliente, id_conta, tipo_str)
            if nova_conta is not None:
                self.__salvar_dados(parent=pop)
                pop.destroy()
                on_atualizar()
                messagebox.showinfo(
                    "Sucesso",
                    f"Conta {nova_conta.id} ({nova_conta.tipo}) aberta para {cliente.nome}!",
                    parent=self.__root,
                )
            else:
                messagebox.showerror("Erro", "Erro ao abrir a conta.", parent=pop)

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

    def __janela_encerrar_conta(
        self, gerente: Gerente, on_atualizar: Callable[[], None]
    ) -> None:
        pop = self.__criar_popup_modal("Encerrar Conta Bancária", largura=360, altura=205)
        card = self.__criar_card_flutuante(largura=310, altura=160, pai=pop)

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

            if gerente.encerrar_conta(self.__banco, id_conta):
                self.__salvar_dados(parent=pop)
                pop.destroy()
                on_atualizar()
                messagebox.showinfo(
                    "Sucesso",
                    f"Conta {id_conta} encerrada com sucesso!",
                    parent=self.__root,
                )
            else:
                messagebox.showerror(
                    "Erro",
                    "Não foi possível encerrar. Verifique se a conta existe e se o saldo está zerado.",
                    parent=pop,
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

    def __janela_remover_cliente(
        self, gerente: Gerente, on_atualizar: Callable[[], None]
    ) -> None:
        pop = self.__criar_popup_modal("Remover Cliente", largura=360, altura=205)
        card = self.__criar_card_flutuante(largura=310, altura=160, pai=pop)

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

            cliente = self.__banco.buscar_cliente(cpf_str)
            if cliente is None:
                messagebox.showerror("Erro", "Cliente não encontrado com este CPF.", parent=pop)
                return

            if not messagebox.askyesno(
                "Confirmar Remoção",
                f"Remover {cliente.nome} e todas as suas contas?",
                parent=pop,
            ):
                return

            if gerente.remover_cliente(self.__banco, cpf_str):
                self.__salvar_dados(parent=pop)
                pop.destroy()
                on_atualizar()
                messagebox.showinfo(
                    "Sucesso",
                    f"Cliente {cliente.nome} removido com sucesso!",
                    parent=self.__root,
                )
            else:
                messagebox.showerror(
                    "Erro",
                    "Todas as contas do cliente precisam estar com saldo zerado.",
                    parent=pop,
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

    # =========================================================================
    # FLUXO DO CLIENTE
    # =========================================================================

    def __menu_cliente(self, cliente: Cliente) -> None:
        self.__limpar_tela()
        contas = cliente.listar_contas()

        self.__criar_cabecalho(f"ÁREA DO CLIENTE: {cliente.nome} (CPF: {cliente.cpf})")

        if not contas:
            card_vazio = self.__criar_card_flutuante(largura=460, altura=200)
            tk.Label(
                card_vazio,
                text="Você ainda não possui contas abertas.\nSolicite a abertura de conta a um gerente.",
                font=("Arial", 11),
                bg=self.COR_CARD,
                fg=self.COR_TEXTO,
            ).pack(expand=True)
            return

        card = tk.Frame(
            self.__root,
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
                self.__salvar_dados()
                atualizar_tela_conta()
                messagebox.showinfo(
                    "Rendimento Aplicado",
                    f"Rendimento de R$ {ganho:.2f} aplicado!\nNovo saldo: R$ {conta.saldo:.2f}",
                    parent=self.__root,
                )
            else:
                messagebox.showinfo(
                    "Rendimento Não Aplicado",
                    "É necessário saldo positivo suficiente na poupança para gerar rendimento.",
                    parent=self.__root,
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
            pop = self.__criar_popup_modal(
                f"{tipo_op} - Conta {conta_atual.id}", largura=360, altura=altura_pop
            )
            card_op = self.__criar_card_flutuante(largura=310, altura=altura_pop - 40, pai=pop)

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
                    conta_destino = self.__banco.buscar_conta(id_destino)
                    if conta_destino is None:
                        messagebox.showerror("Erro", "Conta de destino não encontrada.", parent=pop)
                        return
                    sucesso = cliente.realizar_operacao(
                        conta_atual, Transferencia(valor, conta_destino)
                    )
                else:
                    return

                if sucesso:
                    self.__salvar_dados(parent=pop)
                    pop.destroy()
                    atualizar_tela_conta()
                    messagebox.showinfo(
                        "Sucesso",
                        f"{tipo_op} de R$ {valor:.2f} realizado com sucesso!",
                        parent=self.__root,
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
