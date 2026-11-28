import re
from datetime import datetime
from typing import Optional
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
    COR_FUNDO = "#E8F5E9"
    COR_SOMBRA = "#C8E6C9"
    COR_CARD = "#FFFFFF"
    COR_BORDA = "#A5D6A7"
    COR_PRIMARIA = "#2E7D32"
    COR_PRIMARIA_HOVER = "#1B5E20"
    COR_BOTAO_SEC = "#F1F8E9"
    COR_TEXTO = "#1F2937"
    COR_SUBTEXTO = "#6B7280"

    def __init__(self, banco: Banco, persistencia: PersistenciaBanco):
        self.__banco: Banco = banco
        self.__persistencia: PersistenciaBanco = persistencia
        self.__usuario_logado = None
        self.__root: Optional[tk.Tk] = None

    def iniciar(self) -> None:
        self.__root = tk.Tk()
        self.__root.title(f"{self.__banco.nome_do_banco} - Sistema Bancário 24h")
        self.__root.geometry("760x560")
        self.__root.resizable(False, False)
        self.__root.configure(bg=self.COR_FUNDO)
        self.__root.protocol("WM_DELETE_WINDOW", self.__sair_sistema)

        self.__tela_menu_inicial()
        self.__root.mainloop()

    def __limpar_tela(self) -> None:
        for widget in self.__root.winfo_children():
            widget.destroy()

    def __sair_sistema(self) -> None:
        self.__persistencia.salvar(self.__banco)
        self.__root.destroy()

    def __criar_card_flutuante(self, largura: int, altura: int, pai=None) -> tk.Frame:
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

        card = self.__criar_card_flutuante(largura=440, altura=350)

        tk.Label(
            card,
            text=f"BEM-VINDO AO\n{self.__banco.nome_do_banco.upper()}",
            font=("Arial", 15, "bold"),
            bg=self.COR_CARD,
            fg=self.COR_PRIMARIA,
            wraplength=380,
            justify="center",
        ).pack(pady=(35, 25))

        tk.Button(
            card,
            text="1. Login (Cliente / Gerente)",
            font=("Arial", 10, "bold"),
            width=32,
            height=2,
            bg=self.COR_PRIMARIA,
            fg="#FFFFFF",
            activebackground=self.COR_PRIMARIA_HOVER,
            activeforeground="#FFFFFF",
            relief="flat",
            cursor="hand2",
            command=self.__tela_login,
        ).pack(pady=6)

        tk.Button(
            card,
            text="2. Cadastrar Primeiro Gerente",
            font=("Arial", 10, "bold"),
            width=32,
            height=2,
            bg=self.COR_PRIMARIA,
            fg="#FFFFFF",
            activebackground=self.COR_PRIMARIA_HOVER,
            activeforeground="#FFFFFF",
            relief="flat",
            cursor="hand2",
            command=lambda: self.__tela_cadastro_usuario(eh_gerente=True),
        ).pack(pady=6)

        tk.Button(
            card,
            text="0. Sair do Sistema",
            font=("Arial", 10, "bold"),
            width=32,
            height=1,
            bg=self.COR_PRIMARIA,
            fg="#FFFFFF",
            activebackground=self.COR_PRIMARIA_HOVER,
            activeforeground="#FFFFFF",
            relief="flat",
            cursor="hand2",
            command=self.__sair_sistema,
        ).pack(pady=(12, 0))

    def __tela_login(self) -> None:
        self.__limpar_tela()

        card = self.__criar_card_flutuante(largura=390, altura=380)

        tk.Label(
            card,
            text="Acesso ao Sistema",
            font=("Arial", 16, "bold"),
            bg=self.COR_CARD,
            fg=self.COR_PRIMARIA,
        ).pack(pady=(30, 4))

        tk.Label(
            card,
            text="Informe seu CPF e senha para continuar",
            font=("Arial", 9),
            bg=self.COR_CARD,
            fg=self.COR_SUBTEXTO,
        ).pack(pady=(0, 22))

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
            bg="#F9FBF9",
            fg=self.COR_TEXTO,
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
            bg="#F9FBF9",
            fg=self.COR_TEXTO,
            relief="flat",
            highlightthickness=1,
            highlightbackground=self.COR_SOMBRA,
            highlightcolor=self.COR_PRIMARIA,
        )
        entry_senha.pack(fill="x", ipady=5, pady=(3, 22))

        def autenticar(event=None):
            cpf_str = entry_cpf.get().strip()
            senha = entry_senha.get().strip()

            if not cpf_str or not senha:
                messagebox.showwarning("Aviso", "Preencha CPF e senha.")
                return

            gerente = self.__banco.buscar_gerente(cpf_str)
            cliente = self.__banco.buscar_cliente(cpf_str)

            gerente_ok = gerente is not None and gerente.autenticar(senha)
            cliente_ok = cliente is not None and cliente.autenticar(senha)

            if not gerente_ok and not cliente_ok:
                messagebox.showerror("Erro", "CPF ou senha incorretos.")
                return

            if gerente_ok and cliente_ok:
                entrar_gerente = messagebox.askyesno(
                    "Escolher Perfil",
                    "Este CPF possui cadastro de Gerente e de Cliente.\n"
                    "Deseja acessar o Painel do Gerente?\n\n"
                    "(Clique em 'Não' para entrar na Área do Cliente)",
                )
                if entrar_gerente:
                    self.__usuario_logado = gerente
                    self.__menu_gerente(gerente)
                else:
                    self.__usuario_logado = cliente
                    self.__menu_cliente(cliente)
            elif gerente_ok:
                self.__usuario_logado = gerente
                self.__menu_gerente(gerente)
            else:
                self.__usuario_logado = cliente
                self.__menu_cliente(cliente)

        entry_senha.bind("<Return>", autenticar)

        tk.Button(
            form,
            text="Entrar",
            font=("Arial", 10, "bold"),
            bg=self.COR_PRIMARIA,
            fg="#FFFFFF",
            activebackground=self.COR_PRIMARIA_HOVER,
            activeforeground="#FFFFFF",
            relief="flat",
            cursor="hand2",
            command=autenticar,
        ).pack(fill="x", ipady=6, pady=(0, 8))

        tk.Button(
            form,
            text="Voltar",
            font=("Arial", 9),
            bg=self.COR_BOTAO_SEC,
            fg=self.COR_TEXTO,
            activebackground=self.COR_SOMBRA,
            relief="flat",
            cursor="hand2",
            command=self.__tela_menu_inicial,
        ).pack(fill="x", ipady=4)

    def __tela_cadastro_usuario(self, eh_gerente: bool) -> None:
        self.__limpar_tela()
        titulo = "CADASTRO DE GERENTE" if eh_gerente else "CADASTRAR NOVO CLIENTE"

        card = self.__criar_card_flutuante(largura=660, altura=490)

        tk.Label(
            card,
            text=titulo,
            font=("Arial", 14, "bold"),
            bg=self.COR_CARD,
            fg=self.COR_PRIMARIA,
        ).pack(pady=(16, 10))

        container = tk.Frame(card, bg=self.COR_CARD)
        container.pack(padx=20, pady=4)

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

        campos_pessoais = {}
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
            tk.Label(col_pessoal, text=rotulo, bg=self.COR_CARD, fg=self.COR_TEXTO, font=("Arial", 9)).pack(anchor="w")
            ent = tk.Entry(
                col_pessoal,
                width=32,
                bg="#F9FBF9",
                relief="flat",
                highlightthickness=1,
                highlightbackground=self.COR_SOMBRA,
                highlightcolor=self.COR_PRIMARIA,
                show="*" if chave == "senha" else "",
            )
            ent.pack(ipady=3, pady=(1, 6))
            campos_pessoais[chave] = ent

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

        campos_end = {}
        lista_end = [
            ("rua", "Rua/Logradouro:"),
            ("numero", "Número (ou 'S/N'):"),
            ("bairro", "Bairro:"),
            ("cidade", "Cidade:"),
            ("estado", "Estado (UF - 2 letras):"),
            ("cep", "CEP (8 dígitos):"),
        ]
        for chave, rotulo in lista_end:
            tk.Label(col_end, text=rotulo, bg=self.COR_CARD, fg=self.COR_TEXTO, font=("Arial", 9)).pack(anchor="w")
            ent = tk.Entry(
                col_end,
                width=32,
                bg="#F9FBF9",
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
            if not valido:
                messagebox.showerror("Dados Inválidos", erro)
                return

            if eh_gerente:
                gerente = Gerente(
                    dados_p["nome"],
                    cpf_obj,
                    dados_p["email"],
                    dados_p["nascimento"],
                    dados_p["senha"],
                    endereco_obj,
                    dados_p["matricula"],
                )
                if self.__banco.add_gerente(gerente):
                    self.__persistencia.salvar(self.__banco)
                    messagebox.showinfo("Sucesso", "Gerente cadastrado com sucesso!")
                    self.__tela_menu_inicial()
                else:
                    messagebox.showerror("Erro", "Não foi possível cadastrar o gerente.")
            else:
                gerente_logado: Gerente = self.__usuario_logado
                novo_cliente = Cliente(
                    dados_p["nome"],
                    cpf_obj,
                    dados_p["email"],
                    dados_p["nascimento"],
                    dados_p["senha"],
                    endereco_obj,
                )
                if gerente_logado.cadastrar_cliente(self.__banco, novo_cliente):
                    self.__persistencia.salvar(self.__banco)
                    messagebox.showinfo("Sucesso", f"Cliente {novo_cliente.nome} cadastrado com sucesso!")
                    self.__menu_gerente(gerente_logado)
                else:
                    messagebox.showerror("Erro", "Falha ao cadastrar cliente.")

        botoes = tk.Frame(card, bg=self.COR_CARD)
        botoes.pack(pady=14)
        voltar_cmd = (
            self.__tela_menu_inicial
            if eh_gerente
            else lambda: self.__menu_gerente(self.__usuario_logado)
        )

        tk.Button(
            botoes,
            text="Salvar Cadastro",
            font=("Arial", 10, "bold"),
            width=18,
            bg=self.COR_PRIMARIA,
            fg="#FFFFFF",
            activebackground=self.COR_PRIMARIA_HOVER,
            activeforeground="#FFFFFF",
            relief="flat",
            cursor="hand2",
            command=salvar,
        ).grid(row=0, column=0, padx=8, ipady=4)

        tk.Button(
            botoes,
            text="Voltar",
            font=("Arial", 10),
            width=18,
            bg=self.COR_BOTAO_SEC,
            fg=self.COR_TEXTO,
            activebackground=self.COR_SOMBRA,
            relief="flat",
            cursor="hand2",
            command=voltar_cmd,
        ).grid(row=0, column=1, padx=8, ipady=4)

    # =========================================================================
    # FLUXO DO GERENTE
    # =========================================================================

    def __menu_gerente(self, gerente: Gerente) -> None:
        self.__limpar_tela()

        topo = tk.Frame(self.__root, bg=self.COR_PRIMARIA, padx=20, pady=12)
        topo.pack(fill="x")
        tk.Label(
            topo,
            text=f"PAINEL DO GERENTE: {gerente.nome} (Matrícula: {gerente.matricula})",
            font=("Arial", 11, "bold"),
            bg=self.COR_PRIMARIA,
            fg="#FFFFFF",
        ).pack(side="left")

        tk.Button(
            topo,
            text="Desconectar (Logout)",
            font=("Arial", 9, "bold"),
            bg="#FFFFFF",
            fg=self.COR_PRIMARIA,
            relief="flat",
            cursor="hand2",
            command=self.__tela_menu_inicial,
        ).pack(side="right")

        card = tk.Frame(
            self.__root,
            bg=self.COR_CARD,
            highlightbackground=self.COR_BORDA,
            highlightthickness=1,
        )
        card.pack(fill="both", expand=True, padx=20, pady=18)

        acoes = tk.Frame(card, bg=self.COR_CARD, padx=15, pady=12)
        acoes.pack(fill="x")

        estilo_btn = {
            "font": ("Arial", 9, "bold"),
            "width": 24,
            "bg": self.COR_BOTAO_SEC,
            "fg": self.COR_PRIMARIA,
            "activebackground": self.COR_SOMBRA,
            "relief": "flat",
            "cursor": "hand2",
        }

        tk.Button(
            acoes, text="1. Cadastrar Novo Cliente", **estilo_btn,
            command=lambda: self.__tela_cadastro_usuario(eh_gerente=False),
        ).grid(row=0, column=0, padx=6, pady=5, ipady=5)

        tk.Button(
            acoes, text="2. Abrir Conta para Cliente", **estilo_btn,
            command=lambda: self.__janela_abrir_conta(gerente),
        ).grid(row=0, column=1, padx=6, pady=5, ipady=5)

        tk.Button(
            acoes, text="3. Encerrar Conta", **estilo_btn,
            command=lambda: self.__janela_encerrar_conta(gerente),
        ).grid(row=0, column=2, padx=6, pady=5, ipady=5)

        tk.Button(
            acoes, text="4. Atualizar Relatório", **estilo_btn,
            command=lambda: atualizar_relatorio(),
        ).grid(row=1, column=0, padx=6, pady=5, ipady=5)

        tk.Button(
            acoes, text="5. Remover Cliente", **estilo_btn,
            command=lambda: self.__janela_remover_cliente(gerente),
        ).grid(row=1, column=1, padx=6, pady=5, ipady=5)

        box_relatorio = tk.LabelFrame(
            card, text="Relatório Bancário Geral", font=("Arial", 9, "bold"),
            bg=self.COR_CARD, fg=self.COR_PRIMARIA, padx=10, pady=10,
        )
        box_relatorio.pack(fill="both", expand=True, padx=18, pady=(5, 16))

        texto_relatorio = tk.Text(
            box_relatorio, height=15, state="disabled", font=("Consolas", 9),
            bg="#F9FBF9", fg=self.COR_TEXTO, relief="flat",
        )
        texto_relatorio.pack(fill="both", expand=True)

        def atualizar_relatorio():
            conteudo = gerente.gerar_relatorio_bancario(self.__banco)
            texto_relatorio.config(state="normal")
            texto_relatorio.delete("1.0", tk.END)
            texto_relatorio.insert(tk.END, conteudo)
            texto_relatorio.config(state="disabled")

        atualizar_relatorio()

    def __janela_abrir_conta(self, gerente: Gerente) -> None:
        pop = tk.Toplevel(self.__root)
        pop.title("Abrir Nova Conta")
        pop.geometry("380x290")
        pop.resizable(False, False)
        pop.configure(bg=self.COR_FUNDO)

        card = self.__criar_card_flutuante(largura=330, altura=245, pai=pop)

        tk.Label(card, text="CPF do cliente titular:", bg=self.COR_CARD, fg=self.COR_TEXTO, font=("Arial", 9, "bold")).pack(pady=(16, 2))
        ent_cpf = tk.Entry(card, width=30, bg="#F9FBF9", relief="flat", highlightthickness=1, highlightbackground=self.COR_SOMBRA)
        ent_cpf.pack(ipady=3)

        tk.Label(card, text="Número/ID da nova conta (ex: 1001-X):", bg=self.COR_CARD, fg=self.COR_TEXTO, font=("Arial", 9, "bold")).pack(pady=(10, 2))
        ent_id = tk.Entry(card, width=30, bg="#F9FBF9", relief="flat", highlightthickness=1, highlightbackground=self.COR_SOMBRA)
        ent_id.pack(ipady=3)

        tk.Label(card, text="Tipo de Conta:", bg=self.COR_CARD, fg=self.COR_TEXTO, font=("Arial", 9, "bold")).pack(pady=(10, 2))
        combo_tipo = ttk.Combobox(card, values=["corrente", "poupanca"], state="readonly", width=27)
        combo_tipo.set("corrente")
        combo_tipo.pack()

        def confirmar():
            usuario = self.__banco.buscar_usuario(ent_cpf.get().strip())
            if not isinstance(usuario, Cliente):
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
            nova_conta = gerente.abrir_conta(self.__banco, usuario, id_conta, tipo_str)
            if nova_conta is not None:
                self.__persistencia.salvar(self.__banco)
                messagebox.showinfo("Sucesso", f"Conta {nova_conta.id} ({tipo_str.capitalize()}) aberta para {usuario.nome}!")
                pop.destroy()
                self.__menu_gerente(gerente)
            else:
                messagebox.showerror("Erro", "Erro ao abrir a conta.", parent=pop)

        tk.Button(
            card, text="Abrir Conta", font=("Arial", 10, "bold"), width=18,
            bg=self.COR_PRIMARIA, fg="#FFFFFF", relief="flat", cursor="hand2", command=confirmar,
        ).pack(pady=16, ipady=3)

    def __janela_encerrar_conta(self, gerente: Gerente) -> None:
        pop = tk.Toplevel(self.__root)
        pop.title("Encerrar Conta Bancária")
        pop.geometry("360x200")
        pop.resizable(False, False)
        pop.configure(bg=self.COR_FUNDO)

        card = self.__criar_card_flutuante(largura=310, altura=155, pai=pop)

        tk.Label(card, text="ID da conta a ser encerrada:", bg=self.COR_CARD, fg=self.COR_TEXTO, font=("Arial", 9, "bold")).pack(pady=(22, 6))
        ent_id = tk.Entry(card, width=28, bg="#F9FBF9", relief="flat", highlightthickness=1, highlightbackground=self.COR_SOMBRA)
        ent_id.pack(ipady=3)

        def confirmar():
            id_conta = ent_id.get().strip()
            if gerente.encerrar_conta(self.__banco, id_conta):
                self.__persistencia.salvar(self.__banco)
                messagebox.showinfo("Sucesso", f"Conta {id_conta} encerrada com sucesso!")
                pop.destroy()
                self.__menu_gerente(gerente)
            else:
                messagebox.showerror(
                    "Erro",
                    "Não foi possível encerrar. Verifique se a conta existe e se o saldo está zerado.",
                    parent=pop,
                )

        tk.Button(
            card, text="Encerrar Conta", font=("Arial", 10, "bold"), width=18,
            bg=self.COR_PRIMARIA, fg="#FFFFFF", relief="flat", cursor="hand2", command=confirmar,
        ).pack(pady=16, ipady=3)

    def __janela_remover_cliente(self, gerente: Gerente) -> None:
        pop = tk.Toplevel(self.__root)
        pop.title("Remover Cliente")
        pop.geometry("360x200")
        pop.resizable(False, False)
        pop.configure(bg=self.COR_FUNDO)

        card = self.__criar_card_flutuante(largura=310, altura=155, pai=pop)

        tk.Label(card, text="CPF do cliente a remover:", bg=self.COR_CARD, fg=self.COR_TEXTO, font=("Arial", 9, "bold")).pack(pady=(22, 6))
        ent_cpf = tk.Entry(card, width=28, bg="#F9FBF9", relief="flat", highlightthickness=1, highlightbackground=self.COR_SOMBRA)
        ent_cpf.pack(ipady=3)

        def confirmar():
            cpf_str = ent_cpf.get().strip()
            usuario = self.__banco.buscar_usuario(cpf_str)
            if not isinstance(usuario, Cliente):
                messagebox.showerror("Erro", "Cliente não encontrado com este CPF.", parent=pop)
                return

            if not messagebox.askyesno(
                "Confirmar Remoção",
                f"Remover {usuario.nome} e todas as suas contas?",
                parent=pop,
            ):
                return

            if gerente.remover_cliente(self.__banco, cpf_str):
                self.__persistencia.salvar(self.__banco)
                messagebox.showinfo("Sucesso", f"Cliente {usuario.nome} removido com sucesso!")
                pop.destroy()
                self.__menu_gerente(gerente)
            else:
                messagebox.showerror(
                    "Erro",
                    "Todas as contas do cliente precisam estar com saldo zerado.",
                    parent=pop,
                )

        tk.Button(
            card, text="Remover Cliente", font=("Arial", 10, "bold"), width=18,
            bg=self.COR_PRIMARIA, fg="#FFFFFF", relief="flat", cursor="hand2", command=confirmar,
        ).pack(pady=16, ipady=3)

    # =========================================================================
    # FLUXO DO CLIENTE
    # =========================================================================

    def __menu_cliente(self, cliente: Cliente) -> None:
        self.__limpar_tela()
        contas = cliente.listar_contas()

        topo = tk.Frame(self.__root, bg=self.COR_PRIMARIA, padx=20, pady=12)
        topo.pack(fill="x")
        tk.Label(
            topo,
            text=f"ÁREA DO CLIENTE: {cliente.nome} (CPF: {cliente.cpf})",
            font=("Arial", 11, "bold"),
            bg=self.COR_PRIMARIA,
            fg="#FFFFFF",
        ).pack(side="left")

        tk.Button(
            topo,
            text="Desconectar (Logout)",
            font=("Arial", 9, "bold"),
            bg="#FFFFFF",
            fg=self.COR_PRIMARIA,
            relief="flat",
            cursor="hand2",
            command=self.__tela_menu_inicial,
        ).pack(side="right")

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
        card.pack(fill="both", expand=True, padx=20, pady=18)

        frame_conta = tk.LabelFrame(
            card, text="Conta Selecionada", font=("Arial", 9, "bold"),
            bg=self.COR_CARD, fg=self.COR_PRIMARIA, padx=15, pady=10,
        )
        frame_conta.pack(fill="x", padx=18, pady=(14, 8))

        opcoes_contas = [
            f"[{c.id}] {'Poupança' if isinstance(c, ContaPoupanca) else 'Corrente'}"
            for c in contas
        ]
        combo_contas = ttk.Combobox(frame_conta, values=opcoes_contas, state="readonly", width=26)
        combo_contas.current(0)
        combo_contas.pack(side="left", padx=(0, 18))

        lbl_saldo = tk.Label(frame_conta, text="", font=("Arial", 11, "bold"), bg=self.COR_CARD, fg=self.COR_PRIMARIA)
        lbl_saldo.pack(side="left")

        frame_ops = tk.Frame(card, bg=self.COR_CARD, padx=18, pady=6)
        frame_ops.pack(fill="x")

        def obter_conta_ativa() -> Conta:
            return contas[combo_contas.current()]

        def aplicar_rendimento_poupanca():
            conta = obter_conta_ativa()
            if isinstance(conta, ContaPoupanca):
                conta.aplicar_rendimento()
                self.__persistencia.salvar(self.__banco)
                messagebox.showinfo(
                    "Rendimento Aplicado",
                    f"Rendimento aplicado! Novo saldo: R$ {conta.saldo:.2f}",
                )
                atualizar_tela_conta()

        btn_rendimento = tk.Button(
            frame_ops, text="Simular Rendimento", font=("Arial", 9, "bold"), width=18,
            bg=self.COR_BOTAO_SEC, fg=self.COR_PRIMARIA, activebackground=self.COR_SOMBRA,
            relief="flat", cursor="hand2", command=aplicar_rendimento_poupanca,
        )

        def atualizar_tela_conta(event=None):
            conta = obter_conta_ativa()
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

            relatorio = conta.historico.gerar_relatorio()
            texto_extrato.config(state="normal")
            texto_extrato.delete("1.0", tk.END)
            if relatorio:
                texto_extrato.insert(tk.END, "\n".join(relatorio))
            else:
                texto_extrato.insert(tk.END, "Nenhuma movimentação registrada.")
            texto_extrato.config(state="disabled")

        combo_contas.bind("<<ComboboxSelected>>", atualizar_tela_conta)

        def janela_operacao(tipo_op: str):
            pop = tk.Toplevel(self.__root)
            pop.title(tipo_op)
            altura_pop = 240 if tipo_op == "Transferência" else 195
            pop.geometry(f"350x{altura_pop}")
            pop.resizable(False, False)
            pop.configure(bg=self.COR_FUNDO)

            card_op = self.__criar_card_flutuante(largura=300, altura=altura_pop - 40, pai=pop)

            ent_destino = None
            if tipo_op == "Transferência":
                tk.Label(card_op, text="ID da conta de destino:", bg=self.COR_CARD, fg=self.COR_TEXTO, font=("Arial", 9, "bold")).pack(pady=(14, 2))
                ent_destino = tk.Entry(card_op, width=26, bg="#F9FBF9", relief="flat", highlightthickness=1, highlightbackground=self.COR_SOMBRA)
                ent_destino.pack(ipady=3)

            tk.Label(card_op, text="Valor (R$):", bg=self.COR_CARD, fg=self.COR_TEXTO, font=("Arial", 9, "bold")).pack(pady=(14, 2))
            ent_valor = tk.Entry(card_op, width=26, bg="#F9FBF9", relief="flat", highlightthickness=1, highlightbackground=self.COR_SOMBRA)
            ent_valor.pack(ipady=3)
            ent_valor.focus()

            def executar():
                try:
                    valor = float(ent_valor.get().strip().replace(",", "."))
                    if valor <= 0:
                        raise ValueError
                except ValueError:
                    messagebox.showerror("Erro", "Digite um número positivo válido (ex: 150.50).", parent=pop)
                    return

                conta_atual = obter_conta_ativa()
                if tipo_op == "Depósito":
                    sucesso = cliente.realizar_operacao(conta_atual, Deposito(valor))
                elif tipo_op == "Saque":
                    sucesso = cliente.realizar_operacao(conta_atual, Saque(valor))
                else:
                    id_destino = ent_destino.get().strip()
                    if id_destino == conta_atual.id:
                        messagebox.showerror("Erro", "A conta de destino não pode ser a mesma de origem.", parent=pop)
                        return
                    conta_destino = self.__banco.buscar_conta(id_destino)
                    if conta_destino is None:
                        messagebox.showerror("Erro", "Conta de destino não encontrada.", parent=pop)
                        return
                    sucesso = cliente.realizar_operacao(conta_atual, Transferencia(valor, conta_destino))

                if sucesso:
                    self.__persistencia.salvar(self.__banco)
                    messagebox.showinfo("Sucesso", f"{tipo_op} de R$ {valor:.2f} realizado com sucesso!")
                    pop.destroy()
                    atualizar_tela_conta()
                else:
                    messagebox.showerror(
                        "Operação Recusada",
                        "Verifique saldo disponível, limite ou quantidade de saques diários.",
                        parent=pop,
                    )

            tk.Button(
                card_op, text="Confirmar", font=("Arial", 10, "bold"), width=16,
                bg=self.COR_PRIMARIA, fg="#FFFFFF", relief="flat", cursor="hand2", command=executar,
            ).pack(pady=15, ipady=3)

        tk.Button(
            frame_ops, text="Depositar", font=("Arial", 9, "bold"), width=16,
            bg=self.COR_PRIMARIA, fg="#FFFFFF", activebackground=self.COR_PRIMARIA_HOVER,
            relief="flat", cursor="hand2", command=lambda: janela_operacao("Depósito"),
        ).grid(row=0, column=0, padx=5, ipady=4)

        tk.Button(
            frame_ops, text="Sacar", font=("Arial", 9, "bold"), width=16,
            bg=self.COR_PRIMARIA, fg="#FFFFFF", activebackground=self.COR_PRIMARIA_HOVER,
            relief="flat", cursor="hand2", command=lambda: janela_operacao("Saque"),
        ).grid(row=0, column=1, padx=5, ipady=4)

        tk.Button(
            frame_ops, text="Transferir", font=("Arial", 9, "bold"), width=16,
            bg=self.COR_PRIMARIA, fg="#FFFFFF", activebackground=self.COR_PRIMARIA_HOVER,
            relief="flat", cursor="hand2", command=lambda: janela_operacao("Transferência"),
        ).grid(row=0, column=2, padx=5, ipady=4)

        frame_extrato = tk.LabelFrame(
            card, text="Extrato Bancário", font=("Arial", 9, "bold"),
            bg=self.COR_CARD, fg=self.COR_PRIMARIA, padx=10, pady=10,
        )
        frame_extrato.pack(fill="both", expand=True, padx=18, pady=(8, 16))

        texto_extrato = tk.Text(
            frame_extrato, height=13, state="disabled", font=("Consolas", 9),
            bg="#F9FBF9", fg=self.COR_TEXTO, relief="flat",
        )
        texto_extrato.pack(fill="both", expand=True)

        atualizar_tela_conta()