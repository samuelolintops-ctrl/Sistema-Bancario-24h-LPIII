import re  # Importa o módulo de expressões regulares para validar e-mail e limpar números de CPF/CEP
from datetime import datetime  # Importa a classe datetime para validar a data de nascimento
from typing import Optional  # Importa Optional para indicar variáveis que podem armazenar um objeto ou None
import tkinter as tk  # Importa a biblioteca principal de interface gráfica Tkinter com o apelido tk
from tkinter import ttk, messagebox  # Importa widgets modernos (Combobox) e caixas de alerta pop-up

from classes_banco import (  # Inicia a importação das classes de domínio do pacote classes_banco
    Banco,  # Importa a classe principal que gerencia clientes, gerentes e contas
    CPF,  # Importa a classe responsável por armazenar e validar o CPF
    Endereco,  # Importa a classe que representa o endereço residencial dos usuários
    Cliente,  # Importa a classe que representa um cliente do banco
    Gerente,  # Importa a classe que representa um gerente administrador do banco
    Conta,  # Importa a classe base abstrata de conta bancária
    ContaCorrente,  # Importa a subclasse de Conta Corrente (com cheque especial e limite de saques)
    ContaPoupanca,  # Importa a subclasse de Conta Poupança (com taxa de rendimento)
    Saque,  # Importa a classe de operação financeira de saque
    Deposito,  # Importa a classe de operação financeira de depósito
    Transferencia,  # Importa a classe de operação financeira de transferência entre contas
)  # Fecha o bloco de importações do pacote classes_banco
from persistencia import PersistenciaBanco  # Importa a classe que salva e carrega os dados em arquivo


class SistemaGUI:  # Define a classe principal responsável por toda a interface gráfica do sistema
    COR_FUNDO = "#E8F5E9"  # Define o verde claro suave usado como fundo principal das janelas
    COR_SOMBRA = "#C8E6C9"  # Define o verde médio usado para simular a sombra atrás do card branco
    COR_CARD = "#FFFFFF"  # Define o branco puro usado nos cartões flutuantes de conteúdo
    COR_BORDA = "#A5D6A7"  # Define o tom de verde usado na borda fina dos cartões e campos
    COR_PRIMARIA = "#2E7D32"  # Define o verde escuro principal para títulos e botões de destaque
    COR_PRIMARIA_HOVER = "#1B5E20"  # Define o verde ainda mais escuro exibido ao clicar nos botões principais
    COR_BOTAO_SEC = "#F1F8E9"  # Define o verde bem claro usado nos botões secundários e de voltar
    COR_TEXTO = "#1F2937"  # Define o cinza quase preto usado nos textos principais para boa leitura
    COR_SUBTEXTO = "#6B7280"  # Define o cinza médio usado em legendas e instruções auxiliares

    def __init__(self, banco: Banco, persistencia: PersistenciaBanco):  # Método construtor que recebe o banco e a persistência
        self.__banco: Banco = banco  # Armazena de forma privada a instância do banco com todos os dados
        self.__persistencia: PersistenciaBanco = persistencia  # Armazena de forma privada o gerenciador de salvamento
        self.__usuario_logado = None  # Inicializa o atributo que guardará o Cliente ou Gerente autenticado
        self.__root: Optional[tk.Tk] = None  # Inicializa o atributo que guardará a janela principal do Tkinter

    def iniciar(self) -> None:  # Método público chamado pelo __main__.py para abrir a aplicação gráfica
        self.__root = tk.Tk()  # Cria a janela raiz (principal) do Tkinter
        self.__root.title(f"{self.__banco.nome_do_banco} - Sistema Bancário 24h")  # Define o título na barra superior da janela
        self.__root.geometry("760x560")  # Define a largura (760px) e altura (560px) fixas da janela
        self.__root.resizable(False, False)  # Impede que o usuário redimensione a janela para manter o layout alinhado
        self.__root.configure(bg=self.COR_FUNDO)  # Pinta o fundo da janela principal com o verde claro definido
        self.__root.protocol("WM_DELETE_WINDOW", self.__sair_sistema)  # Garante que clicar no 'X' salve os dados antes de fechar

        self.__tela_menu_inicial()  # Desenha a primeira tela (menu inicial) dentro da janela
        self.__root.mainloop()  # Inicia o loop infinito de eventos do Tkinter que mantém a janela aberta

    def __limpar_tela(self) -> None:  # Método auxiliar para apagar todos os elementos visuais antes de trocar de tela
        for widget in self.__root.winfo_children():  # Percorre cada componente gráfico atualmente exibido na janela raiz
            widget.destroy()  # Remove e destrói o componente da memória e da tela

    def __sair_sistema(self) -> None:  # Método executado ao encerrar o programa pelo botão Sair ou pelo 'X'
        self.__persistencia.salvar(self.__banco)  # Salva o estado atual do banco no arquivo data/banco.pkl
        self.__root.destroy()  # Fecha a janela principal e encerra o loop do Tkinter

    def __criar_card_flutuante(self, largura: int, altura: int, pai=None) -> tk.Frame:  # Cria um painel branco centralizado com sombra
        container = pai if pai is not None else self.__root  # Usa a janela informada (pop-up) ou a janela principal como base
        sombra = tk.Frame(  # Cria um quadro retangular que funcionará como sombra projetada
            container,  # Define em qual janela a sombra será desenhada
            bg=self.COR_SOMBRA,  # Aplica a cor verde média para dar profundidade
            width=largura,  # Define a mesma largura do cartão branco
            height=altura,  # Define a mesma altura do cartão branco
        )  # Fecha a configuração do quadro de sombra
        sombra.place(relx=0.5, rely=0.5, x=6, y=6, anchor="center")  # Centraliza a sombra deslocada 6 pixels para baixo e direita

        card = tk.Frame(  # Cria o cartão branco flutuante onde ficarão os textos e botões
            container,  # Define em qual janela o cartão será desenhado
            bg=self.COR_CARD,  # Aplica o fundo branco puro (#FFFFFF)
            width=largura,  # Define a largura solicitada para o cartão
            height=altura,  # Define a altura solicitada para o cartão
            highlightbackground=self.COR_BORDA,  # Define a cor verde suave da borda externa do cartão
            highlightthickness=1,  # Define a espessura de 1 pixel para a borda do cartão
        )  # Fecha a configuração do cartão branco
        card.place(relx=0.5, rely=0.5, anchor="center")  # Posiciona o cartão exatamente no centro da janela
        card.pack_propagate(False)  # Impede que o cartão encolha automaticamente ao adicionar widgets internos
        return card  # Retorna o cartão branco pronto para receber os elementos da tela

    # =========================================================================
    # VALIDAÇÕES DE CADASTRO
    # =========================================================================

    def __validar_formulario_usuario(  # Define o método que valida todos os campos de cadastro de gerente ou cliente
        self,  # Referência à própria instância da classe SistemaGUI
        dados_p: dict,  # Dicionário contendo os textos digitados nos campos pessoais
        dados_e: dict,  # Dicionário contendo os textos digitados nos campos de endereço
        eh_gerente: bool,  # Booleano indicando se o cadastro é de Gerente (True) ou Cliente (False)
    ) -> tuple[bool, str, Optional[CPF], Optional[Endereco]]:  # Retorna tupla com (valido, mensagem_erro, objeto_CPF, objeto_Endereco)
        if len(dados_p["nome"]) < 3:  # Verifica se o nome digitado possui menos de 3 caracteres
            return False, "O nome completo deve ter pelo menos 3 caracteres.", None, None  # Retorna erro de validação do nome

        cpf_obj = CPF(dados_p["cpf"])  # Instancia um objeto CPF removendo pontuações automaticamente
        if not cpf_obj.validar():  # Executa o cálculo dos dígitos verificadores do CPF
            return False, "CPF inválido! Verifique os 11 dígitos.", None, None  # Retorna erro caso o CPF seja matematicamente inválido

        ja_existe = (  # Verifica se o CPF já está cadastrado no perfil específico (gerente ou cliente)
            self.__banco.buscar_gerente(cpf_obj.numero) is not None  # Procura na lista de gerentes se eh_gerente for True
            if eh_gerente  # Condição que define qual lista do banco será consultada
            else self.__banco.buscar_cliente(cpf_obj.numero) is not None  # Procura apenas na lista de clientes se eh_gerente for False
        )  # Fecha a verificação de duplicidade por perfil
        if ja_existe:  # Se o CPF já existir no mesmo tipo de perfil
            perfil = "gerente" if eh_gerente else "cliente"  # Define o nome do perfil para exibir na mensagem de erro
            return False, f"Já existe um {perfil} cadastrado com este CPF.", None, None  # Retorna erro informando a duplicidade no perfil

        if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w{2,}$", dados_p["email"]):  # Testa se o e-mail segue o padrão nome@dominio.com
            return False, "Formato de e-mail inválido (ex: nome@dominio.com).", None, None  # Retorna erro de formato de e-mail

        try:  # Inicia bloco protegido para tentar converter o texto da data em um objeto real de calendário
            data_obj = datetime.strptime(dados_p["nascimento"], "%d/%m/%Y")  # Converte a string no formato DD/MM/AAAA
            if data_obj > datetime.now():  # Verifica se a data informada é posterior ao dia de hoje
                return False, "A data de nascimento não pode ser no futuro.", None, None  # Retorna erro se a data for futura
        except ValueError:  # Captura falha caso o usuário digite uma data inexistente (ex: 31/02/2000) ou fora do formato
            return False, "Data inválida! Use o formato DD/MM/AAAA.", None, None  # Retorna erro de data inválida

        if eh_gerente and len(dados_p["matricula"]) < 2:  # Se for gerente, exige matrícula com pelo menos 2 caracteres
            return False, "A matrícula funcional deve ter pelo menos 2 caracteres.", None, None  # Retorna erro de matrícula curta

        if len(dados_p["senha"]) < 3:  # Verifica se a senha possui o mínimo de 3 caracteres
            return False, "A senha deve ter pelo menos 3 caracteres.", None, None  # Retorna erro de senha curta

        if len(dados_e["rua"]) < 3:  # Verifica se o nome da rua possui pelo menos 3 caracteres
            return False, "A rua/logradouro deve ter pelo menos 3 caracteres.", None, None  # Retorna erro de rua inválida

        if len(dados_e["numero"]) < 1:  # Verifica se o campo número foi preenchido
            return False, "Informe o número do endereço (ou 'S/N').", None, None  # Retorna erro se o número estiver vazio

        if len(dados_e["bairro"]) < 2:  # Verifica se o bairro possui pelo menos 2 caracteres
            return False, "O bairro deve ter pelo menos 2 caracteres.", None, None  # Retorna erro de bairro inválido

        if len(dados_e["cidade"]) < 2:  # Verifica se a cidade possui pelo menos 2 caracteres
            return False, "A cidade deve ter pelo menos 2 caracteres.", None, None  # Retorna erro de cidade inválida

        uf = dados_e["estado"].upper()  # Converte a sigla do estado para letras maiúsculas
        if len(uf) != 2 or not uf.isalpha():  # Confere se a UF tem exatamente 2 letras (sem números ou símbolos)
            return False, "UF inválida! Digite a sigla com 2 letras (ex: BA, SP, RJ).", None, None  # Retorna erro de UF inválida

        cep = re.sub(r"\D", "", dados_e["cep"])  # Remove traços ou espaços do CEP deixando apenas os dígitos
        if len(cep) != 8:  # Verifica se o CEP possui exatamente 8 números
            return False, "CEP inválido! Digite os 8 números do CEP.", None, None  # Retorna erro de CEP inválido

        endereco_obj = Endereco(  # Instancia o objeto Endereco com todos os dados já validados
            rua=dados_e["rua"],  # Passa o nome da rua
            numero=dados_e["numero"],  # Passa o número do imóvel
            bairro=dados_e["bairro"],  # Passa o nome do bairro
            cidade=dados_e["cidade"],  # Passa o nome da cidade
            estado=uf,  # Passa a sigla UF em maiúsculo
            cep=cep,  # Passa os 8 dígitos do CEP
        )  # Fecha a criação do objeto Endereco
        return True, "", cpf_obj, endereco_obj  # Retorna sucesso (True) junto com os objetos CPF e Endereco prontos
    
    # =========================================================================
    # MENU INICIAL E LOGIN
    # =========================================================================

    def __tela_menu_inicial(self) -> None:  # Constrói a tela inicial com cartão branco flutuante sobre o fundo verde
        self.__limpar_tela()  # Limpa qualquer tela anterior antes de desenhar o menu
        self.__usuario_logado = None  # Garante que nenhum usuário permaneça logado ao voltar ao início

        card = self.__criar_card_flutuante(largura=440, altura=350)  # Cria o cartão branco centralizado de 440x350 pixels

        tk.Label(  # Cria o rótulo de título com o nome do banco
            card,  # Insere o título dentro do cartão branco
            text=f"BEM-VINDO AO\n{self.__banco.nome_do_banco.upper()}",  # Exibe a saudação e o nome do banco em maiúsculas
            font=("Arial", 15, "bold"),  # Define a fonte Arial tamanho 15 em negrito
            bg=self.COR_CARD,  # Define o fundo branco do texto para combinar com o cartão
            fg=self.COR_PRIMARIA,  # Pinta as letras com o verde escuro principal
            wraplength=380,  # Quebra a linha automaticamente se o nome do banco for muito longo
            justify="center",  # Centraliza o texto caso ocupe mais de uma linha
        ).pack(pady=(35, 25))  # Posiciona o título no topo do cartão com espaçamento vertical

        tk.Button(  # Cria o botão principal para acessar a tela de login
            card,  # Insere o botão dentro do cartão branco
            text="1. Login (Cliente / Gerente)",  # Define o texto exibido no botão
            font=("Arial", 10, "bold"),  # Define fonte em negrito para destaque
            width=32,  # Define a largura do botão em caracteres
            height=2,  # Define a altura do botão em linhas de texto
            bg=self.COR_PRIMARIA,  # Define o fundo verde escuro do botão
            fg="#FFFFFF",  # Define a cor branca para o texto do botão
            activebackground=self.COR_PRIMARIA_HOVER,  # Define a cor verde mais escura ao clicar
            activeforeground="#FFFFFF",  # Mantém o texto branco durante o clique
            relief="flat",  # Remove a borda 3D antiga do Tkinter para um visual moderno
            cursor="hand2",  # Muda o cursor do mouse para a mãozinha ao passar por cima
            command=self.__tela_login,  # Define que clicar neste botão abre a tela de login
        ).pack(pady=6)  # Posiciona o botão com margem vertical de 6 pixels

        tk.Button(  # Cria o botão secundário para cadastrar um novo gerente
            card,  # Insere o botão dentro do cartão branco
            text="2. Cadastrar Primeiro Gerente",  # Define o texto do botão
            font=("Arial", 10, "bold"),  # Define a fonte padrão tamanho 10
            width=32,  # Define a mesma largura do botão acima
            height=2,  # Define a altura de 2 linhas
            bg=self.COR_PRIMARIA,  # Define o fundo verde bem claro
            fg="#FFFFFF",  # Define a cor branca para o texto do botão
            activebackground=self.COR_PRIMARIA_HOVER,  # Define a cor verde mais escura ao clicar
            activeforeground="#FFFFFF",  # Mantém o texto branco durante o clique
            relief="flat",  # Remove a borda 3D antiga do Tkinter para um visual moderno
            cursor="hand2",  # Muda o cursor do mouse para a mãozinha ao passar por cima
            command=lambda: self.__tela_cadastro_usuario(eh_gerente=True),  # Abre o formulário configurado para gerente
        ).pack(pady=6)  # Posiciona o botão logo abaixo do anterior

        tk.Button(  # Cria o botão discreto para encerrar a aplicação
            card,  # Insere o botão dentro do cartão branco
            text="0. Sair do Sistema",  # Define o texto do botão de saída
            font=("Arial", 10, "bold"),  # Define a fonte tamanho 10
            width=32,  # Define a largura padrão
            height=1,  # Define altura menor para diferenciar das ações principais
            bg=self.COR_PRIMARIA,  # Usa fundo branco igual ao cartão
            fg="#FFFFFF",  # Define a cor branca para o texto do botão
            activebackground=self.COR_PRIMARIA_HOVER,  # Define a cor verde mais escura ao clicar
            activeforeground="#FFFFFF",  # Mantém o texto branco durante o clique
            relief="flat",  # Mantém estilo plano
            cursor="hand2",  # Exibe cursor de mãozinha
            command=self.__sair_sistema,  # Chama o método que salva os dados e fecha a janela
        ).pack(pady=(12, 0))  # Posiciona o botão na base do cartão

    def __tela_login(self) -> None:  # Constrói a tela de login flutuante branca sobre o fundo verde claro
        self.__limpar_tela()  # Limpa a tela anterior

        card = self.__criar_card_flutuante(largura=390, altura=380)  # Cria o cartão branco flutuante de login

        tk.Label(  # Cria o título do cartão de login
            card,  # Insere o título no cartão branco
            text="Acesso ao Sistema",  # Texto principal do cabeçalho
            font=("Arial", 16, "bold"),  # Fonte grande em negrito
            bg=self.COR_CARD,  # Fundo branco igual ao cartão
            fg=self.COR_PRIMARIA,  # Cor verde escuro principal
        ).pack(pady=(30, 4))  # Posiciona o título no topo com margem superior de 30px

        tk.Label(  # Cria o subtítulo explicativo abaixo do título
            card,  # Insere o subtítulo no cartão branco
            text="Informe seu CPF e senha para continuar",  # Instrução ao usuário
            font=("Arial", 9),  # Fonte menor e leve
            bg=self.COR_CARD,  # Fundo branco
            fg=self.COR_SUBTEXTO,  # Cor cinza suave
        ).pack(pady=(0, 22))  # Posiciona com margem inferior de 22px antes dos campos

        form = tk.Frame(card, bg=self.COR_CARD)  # Cria um container interno branco para alinhar rótulos e caixas à esquerda
        form.pack(padx=40, fill="x")  # Ocupa toda a largura interna descontando 40px de margem nas laterais

        tk.Label(  # Cria o rótulo do campo CPF
            form,  # Insere dentro do container do formulário
            text="CPF:",  # Texto do rótulo
            font=("Arial", 10, "bold"),  # Fonte em negrito
            bg=self.COR_CARD,  # Fundo branco
            fg=self.COR_TEXTO,  # Texto escuro
        ).pack(anchor="w")  # Alinha o rótulo à esquerda ("w" = West/Oeste)

        entry_cpf = tk.Entry(  # Cria o campo de digitação do CPF
            form,  # Insere dentro do formulário
            font=("Arial", 11),  # Define fonte tamanho 11 para facilitar leitura
            bg="#F9FBF9",  # Fundo quase branco levemente esverdeado
            fg=self.COR_TEXTO,  # Texto digitado em cinza escuro
            relief="flat",  # Remove borda 3D padrão
            highlightthickness=1,  # Adiciona contorno fino de 1 pixel
            highlightbackground=self.COR_SOMBRA,  # Cor da borda quando o campo não está focado
            highlightcolor=self.COR_PRIMARIA,  # Cor da borda verde escura quando o campo está selecionado
        )  # Fecha a configuração do campo CPF
        entry_cpf.pack(fill="x", ipady=5, pady=(3, 14))  # Estica na largura do formulário e aumenta altura interna (ipady)
        entry_cpf.focus()  # Coloca o cursor piscando automaticamente no campo CPF ao abrir a tela

        tk.Label(  # Cria o rótulo do campo Senha
            form,  # Insere dentro do formulário
            text="Senha:",  # Texto do rótulo
            font=("Arial", 10, "bold"),  # Fonte em negrito
            bg=self.COR_CARD,  # Fundo branco
            fg=self.COR_TEXTO,  # Texto escuro
        ).pack(anchor="w")  # Alinha o rótulo à esquerda

        entry_senha = tk.Entry(  # Cria o campo de digitação da Senha
            form,  # Insere dentro do formulário
            font=("Arial", 11),  # Fonte tamanho 11
            show="*",  # Mascara os caracteres digitados com asteriscos por segurança
            bg="#F9FBF9",  # Fundo levemente esverdeado
            fg=self.COR_TEXTO,  # Cor do texto
            relief="flat",  # Estilo plano
            highlightthickness=1,  # Borda fina de 1 pixel
            highlightbackground=self.COR_SOMBRA,  # Cor da borda inativa
            highlightcolor=self.COR_PRIMARIA,  # Cor da borda ativa
        )  # Fecha a configuração do campo Senha
        entry_senha.pack(fill="x", ipady=5, pady=(3, 22))  # Posiciona o campo com espaçamento inferior de 22px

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

        entry_senha.bind("<Return>", autenticar)  # Vincula a tecla Enter no campo de senha à função autenticar

        tk.Button(  # Cria o botão verde de confirmação do login
            form,  # Insere dentro do formulário
            text="Entrar",  # Texto do botão
            font=("Arial", 10, "bold"),  # Fonte em negrito
            bg=self.COR_PRIMARIA,  # Fundo verde escuro
            fg="#FFFFFF",  # Texto branco
            activebackground=self.COR_PRIMARIA_HOVER,  # Verde mais escuro ao clicar
            activeforeground="#FFFFFF",  # Texto branco ao clicar
            relief="flat",  # Estilo plano
            cursor="hand2",  # Cursor de mãozinha
            command=autenticar,  # Executa a função autenticar ao clicar
        ).pack(fill="x", ipady=6, pady=(0, 8))  # Preenche toda a largura do formulário

        tk.Button(  # Cria o botão para retornar ao menu inicial
            form,  # Insere dentro do formulário
            text="Voltar",  # Texto do botão
            font=("Arial", 9),  # Fonte tamanho 9
            bg=self.COR_BOTAO_SEC,  # Fundo verde bem claro
            fg=self.COR_TEXTO,  # Texto escuro
            activebackground=self.COR_SOMBRA,  # Fundo ao clicar
            relief="flat",  # Estilo plano
            cursor="hand2",  # Cursor de mãozinha
            command=self.__tela_menu_inicial,  # Retorna para o menu inicial
        ).pack(fill="x", ipady=4)  # Preenche toda a largura do formulário

    def __tela_cadastro_usuario(self, eh_gerente: bool) -> None:  # Constrói a tela de cadastro de Gerente ou Cliente
        self.__limpar_tela()  # Limpa a tela anterior
        titulo = "CADASTRO DE GERENTE" if eh_gerente else "CADASTRAR NOVO CLIENTE"  # Escolhe o título conforme o perfil

        card = self.__criar_card_flutuante(largura=660, altura=490)  # Cria um cartão branco amplo para comportar 2 colunas

        tk.Label(  # Cria o título no topo do cartão
            card,  # Insere no cartão branco
            text=titulo,  # Texto dinâmico (Gerente ou Cliente)
            font=("Arial", 14, "bold"),  # Fonte em negrito
            bg=self.COR_CARD,  # Fundo branco
            fg=self.COR_PRIMARIA,  # Cor verde escuro
        ).pack(pady=(16, 10))  # Posiciona no topo do cartão

        container = tk.Frame(card, bg=self.COR_CARD)  # Cria container branco para organizar as duas colunas lado a lado
        container.pack(padx=20, pady=4)  # Adiciona margens laterais

        col_pessoal = tk.LabelFrame(  # Cria a caixa agrupadora da esquerda para dados pessoais
            container,  # Insere no container
            text="Dados Pessoais",  # Título da moldura
            font=("Arial", 9, "bold"),  # Fonte do título da moldura
            bg=self.COR_CARD,  # Fundo branco
            fg=self.COR_PRIMARIA,  # Cor verde no título da moldura
            padx=12,  # Espaçamento interno horizontal
            pady=8,  # Espaçamento interno vertical
        )  # Fecha configuração da coluna esquerda
        col_pessoal.grid(row=0, column=0, padx=10, sticky="n")  # Posiciona na linha 0, coluna 0 alinhada ao topo

        campos_pessoais = {}  # Dicionário que armazenará as referências dos Entrys pessoais para leitura posterior
        lista_pessoal = [  # Lista de tuplas (chave_interna, texto_exibido) para montar os campos em loop
            ("nome", "Nome completo:"),  # Campo de nome
            ("cpf", "CPF (11 dígitos):"),  # Campo de CPF
            ("email", "E-mail:"),  # Campo de e-mail
            ("nascimento", "Data de nascimento (DD/MM/AAAA):"),  # Campo de data de nascimento
            ("senha", "Senha (mín. 3 caracteres):"),  # Campo de senha
        ]  # Fecha a lista padrão de campos pessoais
        if eh_gerente:  # Se o cadastro for de gerente, insere também o campo de matrícula funcional
            lista_pessoal.insert(4, ("matricula", "Matrícula funcional:"))  # Insere a matrícula antes do campo senha

        for chave, rotulo in lista_pessoal:  # Percorre cada item da lista para criar rótulo e caixa de texto
            tk.Label(col_pessoal, text=rotulo, bg=self.COR_CARD, fg=self.COR_TEXTO, font=("Arial", 9)).pack(anchor="w")  # Cria rótulo
            ent = tk.Entry(  # Cria caixa de entrada de texto
                col_pessoal,  # Insere na coluna pessoal
                width=32,  # Largura de 32 caracteres
                bg="#F9FBF9",  # Fundo levemente esverdeado
                relief="flat",  # Estilo plano
                highlightthickness=1,  # Borda fina
                highlightbackground=self.COR_SOMBRA,  # Cor da borda
                highlightcolor=self.COR_PRIMARIA,  # Cor da borda quando selecionado
                show="*" if chave == "senha" else "",  # Oculta caracteres com '*' apenas se for o campo senha
            )  # Fecha configuração da caixa de texto
            ent.pack(ipady=3, pady=(1, 6))  # Posiciona a caixa de texto com espaçamento
            campos_pessoais[chave] = ent  # Salva o widget no dicionário pela sua chave

        col_end = tk.LabelFrame(  # Cria a caixa agrupadora da direita para o endereço
            container,  # Insere no container
            text="Dados de Endereço",  # Título da moldura
            font=("Arial", 9, "bold"),  # Fonte em negrito
            bg=self.COR_CARD,  # Fundo branco
            fg=self.COR_PRIMARIA,  # Cor verde escuro
            padx=12,  # Espaçamento interno horizontal
            pady=8,  # Espaçamento interno vertical
        )  # Fecha configuração da coluna direita
        col_end.grid(row=0, column=1, padx=10, sticky="n")  # Posiciona na linha 0, coluna 1 alinhada ao topo

        campos_end = {}  # Dicionário que armazenará os Entrys de endereço
        lista_end = [  # Lista de campos de endereço
            ("rua", "Rua/Logradouro:"),  # Campo rua
            ("numero", "Número (ou 'S/N'):"),  # Campo número
            ("bairro", "Bairro:"),  # Campo bairro
            ("cidade", "Cidade:"),  # Campo cidade
            ("estado", "Estado (UF - 2 letras):"),  # Campo UF
            ("cep", "CEP (8 dígitos):"),  # Campo CEP
        ]  # Fecha lista de campos de endereço
        for chave, rotulo in lista_end:  # Percorre cada campo de endereço
            tk.Label(col_end, text=rotulo, bg=self.COR_CARD, fg=self.COR_TEXTO, font=("Arial", 9)).pack(anchor="w")  # Cria rótulo
            ent = tk.Entry(  # Cria caixa de texto do endereço
                col_end,  # Insere na coluna de endereço
                width=32,  # Largura de 32 caracteres
                bg="#F9FBF9",  # Fundo levemente esverdeado
                relief="flat",  # Estilo plano
                highlightthickness=1,  # Borda fina
                highlightbackground=self.COR_SOMBRA,  # Cor da borda inativa
                highlightcolor=self.COR_PRIMARIA,  # Cor da borda ativa
            )  # Fecha configuração do campo
            ent.pack(ipady=3, pady=(1, 6))  # Posiciona o campo na coluna
            campos_end[chave] = ent  # Armazena o campo no dicionário

        def salvar():  # Função interna executada ao clicar em Salvar Cadastro
            dados_p = {k: v.get().strip() for k, v in campos_pessoais.items()}  # Extrai os textos digitados nos campos pessoais
            dados_e = {k: v.get().strip() for k, v in campos_end.items()}  # Extrai os textos digitados nos campos de endereço

            valido, erro, cpf_obj, endereco_obj = self.__validar_formulario_usuario(  # Executa todas as validações
                dados_p, dados_e, eh_gerente  # Passa os dicionários e o tipo de usuário
            )  # Recebe o resultado da validação
            if not valido:  # Se alguma regra de validação falhar
                messagebox.showerror("Dados Inválidos", erro)  # Mostra exatamente qual campo está incorreto
                return  # Interrompe o salvamento

            if eh_gerente:  # Se estiver cadastrando um Gerente
                gerente = Gerente(  # Instancia o objeto Gerente com os dados validados
                    dados_p["nome"],  # Nome completo
                    cpf_obj,  # Objeto CPF validado
                    dados_p["email"],  # E-mail validado
                    dados_p["nascimento"],  # Data de nascimento validada
                    dados_p["senha"],  # Senha definida
                    endereco_obj,  # Objeto Endereco validado
                    dados_p["matricula"],  # Matrícula funcional
                )  # Fecha instanciação do Gerente
                if self.__banco.add_gerente(gerente):  # Adiciona o gerente no banco
                    self.__persistencia.salvar(self.__banco)  # Persiste o banco atualizado no disco
                    messagebox.showinfo("Sucesso", "Gerente cadastrado com sucesso!")  # Exibe confirmação
                    self.__tela_menu_inicial()  # Volta ao menu inicial para permitir o login
                else:  # Caso ocorra alguma falha inesperada ao adicionar
                    messagebox.showerror("Erro", "Não foi possível cadastrar o gerente.")  # Exibe mensagem de erro
            else:  # Se estiver cadastrando um Cliente (feito pelo gerente logado)
                gerente_logado: Gerente = self.__usuario_logado  # Recupera a referência do gerente logado
                novo_cliente = Cliente(  # Instancia o novo Cliente
                    dados_p["nome"],  # Nome completo
                    cpf_obj,  # Objeto CPF
                    dados_p["email"],  # E-mail
                    dados_p["nascimento"],  # Data de nascimento
                    dados_p["senha"],  # Senha inicial
                    endereco_obj,  # Objeto Endereco
                )  # Fecha instanciação do Cliente
                if gerente_logado.cadastrar_cliente(self.__banco, novo_cliente):  # Registra o cliente através do gerente
                    self.__persistencia.salvar(self.__banco)  # Salva os dados no arquivo
                    messagebox.showinfo("Sucesso", f"Cliente {novo_cliente.nome} cadastrado com sucesso!")  # Confirma cadastro
                    self.__menu_gerente(gerente_logado)  # Retorna ao painel do gerente
                else:  # Caso falhe o cadastro
                    messagebox.showerror("Erro", "Falha ao cadastrar cliente.")  # Exibe mensagem de erro

        botoes = tk.Frame(card, bg=self.COR_CARD)  # Cria barra inferior branca para os botões Salvar e Voltar
        botoes.pack(pady=14)  # Posiciona a barra de botões
        voltar_cmd = (  # Define para onde o botão Voltar deve levar
            self.__tela_menu_inicial  # Se for cadastro inicial de gerente, volta ao menu inicial
            if eh_gerente  # Condição verificando se é gerente
            else lambda: self.__menu_gerente(self.__usuario_logado)  # Se for cadastro de cliente, volta ao painel do gerente
        )  # Fecha definição do comando de retorno

        tk.Button(  # Cria botão de salvar cadastro
            botoes,  # Insere na barra de botões
            text="Salvar Cadastro",  # Texto do botão
            font=("Arial", 10, "bold"),  # Fonte em negrito
            width=18,  # Largura do botão
            bg=self.COR_PRIMARIA,  # Fundo verde escuro
            fg="#FFFFFF",  # Texto branco
            activebackground=self.COR_PRIMARIA_HOVER,  # Verde escuro ao clicar
            activeforeground="#FFFFFF",  # Texto branco ao clicar
            relief="flat",  # Estilo plano
            cursor="hand2",  # Cursor de mãozinha
            command=salvar,  # Chama a função salvar
        ).grid(row=0, column=0, padx=8, ipady=4)  # Posiciona na coluna 0 da barra de botões

        tk.Button(  # Cria botão de voltar
            botoes,  # Insere na barra de botões
            text="Voltar",  # Texto do botão
            font=("Arial", 10),  # Fonte padrão
            width=18,  # Largura igual ao botão salvar
            bg=self.COR_BOTAO_SEC,  # Fundo verde claro
            fg=self.COR_TEXTO,  # Texto escuro
            activebackground=self.COR_SOMBRA,  # Fundo ao clicar
            relief="flat",  # Estilo plano
            cursor="hand2",  # Cursor de mãozinha
            command=voltar_cmd,  # Chama a tela anterior correspondente
        ).grid(row=0, column=1, padx=8, ipady=4)  # Posiciona na coluna 1 ao lado do botão salvar

    # =========================================================================
    # FLUXO DO GERENTE
    # =========================================================================

    def __menu_gerente(self, gerente: Gerente) -> None:  # Constrói o painel administrativo do Gerente
        self.__limpar_tela()  # Limpa a tela anterior

        topo = tk.Frame(self.__root, bg=self.COR_PRIMARIA, padx=20, pady=12)  # Cria barra superior verde escura de cabeçalho
        topo.pack(fill="x")  # Estica a barra por toda a largura da janela
        tk.Label(  # Exibe o nome e matrícula do gerente logado
            topo,  # Insere na barra superior
            text=f"PAINEL DO GERENTE: {gerente.nome} (Matrícula: {gerente.matricula})",  # Texto identificador
            font=("Arial", 11, "bold"),  # Fonte em negrito
            bg=self.COR_PRIMARIA,  # Fundo verde escuro igual à barra
            fg="#FFFFFF",  # Texto branco
        ).pack(side="left")  # Alinha à esquerda da barra superior

        tk.Button(  # Cria botão de Logout no canto direito da barra
            topo,  # Insere na barra superior
            text="Desconectar (Logout)",  # Texto do botão
            font=("Arial", 9, "bold"),  # Fonte tamanho 9 em negrito
            bg="#FFFFFF",  # Fundo branco para destacar na barra verde
            fg=self.COR_PRIMARIA,  # Texto verde escuro
            relief="flat",  # Estilo plano
            cursor="hand2",  # Cursor de mãozinha
            command=self.__tela_menu_inicial,  # Encerra a sessão e volta ao menu inicial
        ).pack(side="right")  # Alinha à direita da barra superior

        card = tk.Frame(  # Cria o cartão branco principal para os botões e relatório do gerente
            self.__root,  # Insere na janela raiz
            bg=self.COR_CARD,  # Fundo branco
            highlightbackground=self.COR_BORDA,  # Borda verde suave
            highlightthickness=1,  # Espessura da borda
        )  # Fecha configuração do cartão
        card.pack(fill="both", expand=True, padx=20, pady=18)  # Preenche a área restante da tela com margem verde ao redor

        acoes = tk.Frame(card, bg=self.COR_CARD, padx=15, pady=12)  # Cria grade para os botões de ação administrativa
        acoes.pack(fill="x")  # Estica horizontalmente dentro do cartão

        estilo_btn = {  # Dicionário com o estilo visual compartilhado pelos botões administrativos
            "font": ("Arial", 9, "bold"),  # Fonte em negrito
            "width": 24,  # Largura uniforme dos botões
            "bg": self.COR_BOTAO_SEC,  # Fundo verde claro suave
            "fg": self.COR_PRIMARIA,  # Texto verde escuro
            "activebackground": self.COR_SOMBRA,  # Fundo ao clicar
            "relief": "flat",  # Estilo plano
            "cursor": "hand2",  # Cursor de mãozinha
        }  # Fecha dicionário de estilo

        tk.Button(  # Botão 1: Cadastrar Novo Cliente
            acoes, text="1. Cadastrar Novo Cliente", **estilo_btn,  # Aplica texto e estilo padrão
            command=lambda: self.__tela_cadastro_usuario(eh_gerente=False),  # Abre formulário de cadastro de cliente
        ).grid(row=0, column=0, padx=6, pady=5, ipady=5)  # Posiciona na linha 0, coluna 0

        tk.Button(  # Botão 2: Abrir Conta para Cliente
            acoes, text="2. Abrir Conta para Cliente", **estilo_btn,  # Aplica texto e estilo padrão
            command=lambda: self.__janela_abrir_conta(gerente),  # Abre pop-up de criação de conta
        ).grid(row=0, column=1, padx=6, pady=5, ipady=5)  # Posiciona na linha 0, coluna 1

        tk.Button(  # Botão 3: Encerrar Conta
            acoes, text="3. Encerrar Conta", **estilo_btn,  # Aplica texto e estilo padrão
            command=lambda: self.__janela_encerrar_conta(gerente),  # Abre pop-up de encerramento de conta
        ).grid(row=0, column=2, padx=6, pady=5, ipady=5)  # Posiciona na linha 0, coluna 2

        tk.Button(  # Botão 4: Atualizar Relatório
            acoes, text="4. Atualizar Relatório", **estilo_btn,  # Aplica texto e estilo padrão
            command=lambda: atualizar_relatorio(),  # Recarrega o texto do relatório bancário
        ).grid(row=1, column=0, padx=6, pady=5, ipady=5)  # Posiciona na linha 1, coluna 0

        tk.Button(  # Botão 5: Remover Cliente
            acoes, text="5. Remover Cliente", **estilo_btn,  # Aplica texto e estilo padrão
            command=lambda: self.__janela_remover_cliente(gerente),  # Abre pop-up de remoção de cliente
        ).grid(row=1, column=1, padx=6, pady=5, ipady=5)  # Posiciona na linha 1, coluna 1

        box_relatorio = tk.LabelFrame(  # Cria moldura para exibir o relatório geral do banco
            card, text="Relatório Bancário Geral", font=("Arial", 9, "bold"),  # Título da moldura
            bg=self.COR_CARD, fg=self.COR_PRIMARIA, padx=10, pady=10,  # Cores e margens internas
        )  # Fecha configuração da moldura
        box_relatorio.pack(fill="both", expand=True, padx=18, pady=(5, 16))  # Expande até a base do cartão

        texto_relatorio = tk.Text(  # Cria área de texto multilinhas para listar clientes, gerentes e contas
            box_relatorio, height=15, state="disabled", font=("Consolas", 9),  # Fonte monoespaçada e somente leitura
            bg="#F9FBF9", fg=self.COR_TEXTO, relief="flat",  # Fundo suave sem borda 3D
        )  # Fecha configuração da área de texto
        texto_relatorio.pack(fill="both", expand=True)  # Preenche todo o interior da moldura

        def atualizar_relatorio():  # Função interna para preencher ou atualizar o texto do relatório
            conteudo = gerente.gerar_relatorio_bancario(self.__banco)  # Obtém a string formatada do relatório na classe Gerente
            texto_relatorio.config(state="normal")  # Libera temporariamente a edição do widget Text
            texto_relatorio.delete("1.0", tk.END)  # Apaga todo o texto antigo da linha 1 até o fim
            texto_relatorio.insert(tk.END, conteudo)  # Insere o relatório atualizado
            texto_relatorio.config(state="disabled")  # Bloqueia novamente para o usuário não apagar o relatório

        atualizar_relatorio()  # Carrega o relatório automaticamente assim que o painel do gerente abre

    def __janela_abrir_conta(self, gerente: Gerente) -> None:  # Abre janela secundária (pop-up) para abrir conta
        pop = tk.Toplevel(self.__root)  # Cria uma janela flutuante filha da janela principal
        pop.title("Abrir Nova Conta")  # Define o título da janela pop-up
        pop.geometry("380x290")  # Define o tamanho da janela pop-up
        pop.resizable(False, False)  # Impede redimensionamento
        pop.configure(bg=self.COR_FUNDO)  # Aplica o fundo verde claro

        card = self.__criar_card_flutuante(largura=330, altura=245, pai=pop)  # Cria o cartão branco dentro do pop-up

        tk.Label(card, text="CPF do cliente titular:", bg=self.COR_CARD, fg=self.COR_TEXTO, font=("Arial", 9, "bold")).pack(pady=(16, 2))  # Rótulo CPF
        ent_cpf = tk.Entry(card, width=30, bg="#F9FBF9", relief="flat", highlightthickness=1, highlightbackground=self.COR_SOMBRA)  # Campo CPF
        ent_cpf.pack(ipady=3)  # Posiciona campo CPF

        tk.Label(card, text="Número/ID da nova conta (ex: 1001-X):", bg=self.COR_CARD, fg=self.COR_TEXTO, font=("Arial", 9, "bold")).pack(pady=(10, 2))  # Rótulo ID
        ent_id = tk.Entry(card, width=30, bg="#F9FBF9", relief="flat", highlightthickness=1, highlightbackground=self.COR_SOMBRA)  # Campo ID
        ent_id.pack(ipady=3)  # Posiciona campo ID

        tk.Label(card, text="Tipo de Conta:", bg=self.COR_CARD, fg=self.COR_TEXTO, font=("Arial", 9, "bold")).pack(pady=(10, 2))  # Rótulo Tipo
        combo_tipo = ttk.Combobox(card, values=["corrente", "poupanca"], state="readonly", width=27)  # Lista suspensa com os tipos de conta
        combo_tipo.set("corrente")  # Seleciona 'corrente' como opção inicial padrão
        combo_tipo.pack()  # Posiciona a lista suspensa

        def confirmar():  # Função executada ao clicar em Abrir Conta
            usuario = self.__banco.buscar_usuario(ent_cpf.get().strip())  # Busca o titular pelo CPF informado
            if not isinstance(usuario, Cliente):  # Verifica se o usuário encontrado é realmente um Cliente
                messagebox.showerror("Erro", "Cliente não encontrado com este CPF.", parent=pop)  # Mostra erro sobre o pop-up
                return  # Interrompe criação

            id_conta = ent_id.get().strip()  # Lê o identificador digitado para a nova conta
            if len(id_conta) < 2:  # Exige ao menos 2 caracteres no ID
                messagebox.showwarning("Aviso", "Informe um ID com pelo menos 2 caracteres.", parent=pop)  # Exibe aviso
                return  # Interrompe criação

            if self.__banco.buscar_conta(id_conta) is not None:  # Verifica se já existe outra conta com o mesmo ID
                messagebox.showerror("Erro", "Já existe uma conta com este ID.", parent=pop)  # Exibe erro de ID duplicado
                return  # Interrompe criação

            tipo_str = combo_tipo.get()  # Obtém o tipo selecionado ('corrente' ou 'poupanca')
            nova_conta = gerente.abrir_conta(self.__banco, usuario, id_conta, tipo_str)  # Cria e vincula a conta pelo gerente
            if nova_conta is not None:  # Verifica se a conta foi criada com sucesso
                self.__persistencia.salvar(self.__banco)  # Salva o banco atualizado no arquivo
                messagebox.showinfo("Sucesso", f"Conta {nova_conta.id} ({tipo_str.capitalize()}) aberta para {usuario.nome}!")  # Confirma
                pop.destroy()  # Fecha a janela pop-up
                self.__menu_gerente(gerente)  # Atualiza o painel do gerente com a nova conta no relatório
            else:  # Caso ocorra erro na criação
                messagebox.showerror("Erro", "Erro ao abrir a conta.", parent=pop)  # Exibe alerta de erro

        tk.Button(  # Cria botão de confirmação da abertura de conta
            card, text="Abrir Conta", font=("Arial", 10, "bold"), width=18,  # Texto e dimensões
            bg=self.COR_PRIMARIA, fg="#FFFFFF", relief="flat", cursor="hand2", command=confirmar,  # Cores e comando
        ).pack(pady=16, ipady=3)  # Posiciona o botão na base do cartão

    def __janela_encerrar_conta(self, gerente: Gerente) -> None:  # Abre pop-up para encerrar uma conta com saldo zerado
        pop = tk.Toplevel(self.__root)  # Cria janela secundária
        pop.title("Encerrar Conta Bancária")  # Título da janela
        pop.geometry("360x200")  # Dimensões do pop-up
        pop.resizable(False, False)  # Bloqueia redimensionamento
        pop.configure(bg=self.COR_FUNDO)  # Fundo verde claro

        card = self.__criar_card_flutuante(largura=310, altura=155, pai=pop)  # Cartão branco centralizado

        tk.Label(card, text="ID da conta a ser encerrada:", bg=self.COR_CARD, fg=self.COR_TEXTO, font=("Arial", 9, "bold")).pack(pady=(22, 6))  # Rótulo
        ent_id = tk.Entry(card, width=28, bg="#F9FBF9", relief="flat", highlightthickness=1, highlightbackground=self.COR_SOMBRA)  # Campo ID
        ent_id.pack(ipady=3)  # Posiciona campo ID

        def confirmar():  # Função executada ao confirmar encerramento
            id_conta = ent_id.get().strip()  # Lê o ID digitado
            if gerente.encerrar_conta(self.__banco, id_conta):  # Tenta remover a conta (só permite se saldo == 0.0)
                self.__persistencia.salvar(self.__banco)  # Salva alteração no arquivo
                messagebox.showinfo("Sucesso", f"Conta {id_conta} encerrada com sucesso!")  # Exibe confirmação
                pop.destroy()  # Fecha pop-up
                self.__menu_gerente(gerente)  # Atualiza relatório no painel do gerente
            else:  # Caso a conta não exista ou tenha saldo positivo/negativo
                messagebox.showerror(  # Exibe mensagem explicativa
                    "Erro",  # Título do alerta
                    "Não foi possível encerrar. Verifique se a conta existe e se o saldo está zerado.",  # Mensagem
                    parent=pop,  # Mantém alerta vinculado ao pop-up
                )  # Fecha alerta

        tk.Button(  # Cria botão de encerrar conta
            card, text="Encerrar Conta", font=("Arial", 10, "bold"), width=18,  # Texto e dimensões
            bg=self.COR_PRIMARIA, fg="#FFFFFF", relief="flat", cursor="hand2", command=confirmar,  # Cores e ação
        ).pack(pady=16, ipady=3)  # Posiciona botão

    def __janela_remover_cliente(self, gerente: Gerente) -> None:  # Abre pop-up para remover um cliente do banco
        pop = tk.Toplevel(self.__root)  # Cria janela secundária
        pop.title("Remover Cliente")  # Título da janela
        pop.geometry("360x200")  # Dimensões
        pop.resizable(False, False)  # Bloqueia redimensionamento
        pop.configure(bg=self.COR_FUNDO)  # Fundo verde claro

        card = self.__criar_card_flutuante(largura=310, altura=155, pai=pop)  # Cartão branco centralizado

        tk.Label(card, text="CPF do cliente a remover:", bg=self.COR_CARD, fg=self.COR_TEXTO, font=("Arial", 9, "bold")).pack(pady=(22, 6))  # Rótulo
        ent_cpf = tk.Entry(card, width=28, bg="#F9FBF9", relief="flat", highlightthickness=1, highlightbackground=self.COR_SOMBRA)  # Campo CPF
        ent_cpf.pack(ipady=3)  # Posiciona campo CPF

        def confirmar():  # Função executada ao clicar em Remover Cliente
            cpf_str = ent_cpf.get().strip()  # Lê o CPF informado
            usuario = self.__banco.buscar_usuario(cpf_str)  # Busca o usuário no banco
            if not isinstance(usuario, Cliente):  # Confirma se é um cliente cadastrado
                messagebox.showerror("Erro", "Cliente não encontrado com este CPF.", parent=pop)  # Exibe erro
                return  # Interrompe ação

            if not messagebox.askyesno(  # Exibe caixa de confirmação Sim/Não antes de excluir
                "Confirmar Remoção",  # Título da pergunta
                f"Remover {usuario.nome} e todas as suas contas?",  # Pergunta de confirmação
                parent=pop,  # Vincula ao pop-up
            ):  # Se o gerente clicar em 'Não'
                return  # Cancela a exclusão

            if gerente.remover_cliente(self.__banco, cpf_str):  # Remove cliente e suas contas caso todas estejam zeradas
                self.__persistencia.salvar(self.__banco)  # Salva alteração no disco
                messagebox.showinfo("Sucesso", f"Cliente {usuario.nome} removido com sucesso!")  # Exibe confirmação
                pop.destroy()  # Fecha pop-up
                self.__menu_gerente(gerente)  # Atualiza painel do gerente
            else:  # Caso alguma conta do cliente ainda possua saldo
                messagebox.showerror(  # Exibe mensagem de erro
                    "Erro",  # Título
                    "Todas as contas do cliente precisam estar com saldo zerado.",  # Motivo da recusa
                    parent=pop,  # Vincula ao pop-up
                )  # Fecha alerta

        tk.Button(  # Cria botão de remover cliente
            card, text="Remover Cliente", font=("Arial", 10, "bold"), width=18,  # Texto e dimensões
            bg=self.COR_PRIMARIA, fg="#FFFFFF", relief="flat", cursor="hand2", command=confirmar,  # Cores e comando
        ).pack(pady=16, ipady=3)  # Posiciona botão

    # =========================================================================
    # FLUXO DO CLIENTE
    # =========================================================================

    def __menu_cliente(self, cliente: Cliente) -> None:  # Constrói a área bancária do Cliente logado
        self.__limpar_tela()  # Limpa a tela anterior
        contas = cliente.listar_contas()  # Obtém a lista de contas vinculadas ao cliente

        topo = tk.Frame(self.__root, bg=self.COR_PRIMARIA, padx=20, pady=12)  # Cria barra superior verde escura
        topo.pack(fill="x")  # Estica na largura total
        tk.Label(  # Exibe nome e CPF formatado do cliente
            topo,  # Insere na barra superior
            text=f"ÁREA DO CLIENTE: {cliente.nome} (CPF: {cliente.cpf})",  # Texto de identificação
            font=("Arial", 11, "bold"),  # Fonte em negrito
            bg=self.COR_PRIMARIA,  # Fundo verde escuro
            fg="#FFFFFF",  # Texto branco
        ).pack(side="left")  # Alinha à esquerda

        tk.Button(  # Cria botão de Logout
            topo,  # Insere na barra superior
            text="Desconectar (Logout)",  # Texto do botão
            font=("Arial", 9, "bold"),  # Fonte em negrito
            bg="#FFFFFF",  # Fundo branco
            fg=self.COR_PRIMARIA,  # Texto verde escuro
            relief="flat",  # Estilo plano
            cursor="hand2",  # Cursor de mãozinha
            command=self.__tela_menu_inicial,  # Volta para o menu inicial
        ).pack(side="right")  # Alinha à direita

        if not contas:  # Verifica se o cliente ainda não possui nenhuma conta aberta
            card_vazio = self.__criar_card_flutuante(largura=460, altura=200)  # Cria cartão branco informativo
            tk.Label(  # Exibe aviso orientando procurar o gerente
                card_vazio,  # Insere no cartão branco
                text="Você ainda não possui contas abertas.\nSolicite a abertura de conta a um gerente.",  # Mensagem
                font=("Arial", 11),  # Fonte tamanho 11
                bg=self.COR_CARD,  # Fundo branco
                fg=self.COR_TEXTO,  # Texto escuro
            ).pack(expand=True)  # Centraliza o texto dentro do cartão
            return  # Encerra a montagem da tela pois não há contas para movimentar

        card = tk.Frame(  # Cria o cartão branco principal da área do cliente
            self.__root,  # Insere na janela raiz
            bg=self.COR_CARD,  # Fundo branco
            highlightbackground=self.COR_BORDA,  # Borda verde suave
            highlightthickness=1,  # Espessura de 1px
        )  # Fecha configuração do cartão
        card.pack(fill="both", expand=True, padx=20, pady=18)  # Preenche a tela deixando margem verde ao redor

        frame_conta = tk.LabelFrame(  # Cria caixa de seleção da conta ativa e exibição de saldo
            card, text="Conta Selecionada", font=("Arial", 9, "bold"),  # Título da moldura
            bg=self.COR_CARD, fg=self.COR_PRIMARIA, padx=15, pady=10,  # Cores e espaçamento interno
        )  # Fecha configuração da moldura
        frame_conta.pack(fill="x", padx=18, pady=(14, 8))  # Posiciona no topo do cartão branco

        opcoes_contas = [  # Monta a lista de textos para o seletor de contas (ex: "[1001-C] Corrente")
            f"[{c.id}] {'Poupança' if isinstance(c, ContaPoupanca) else 'Corrente'}"  # Formata ID e tipo de cada conta
            for c in contas  # Itera sobre todas as contas do cliente
        ]  # Fecha lista de opções
        combo_contas = ttk.Combobox(frame_conta, values=opcoes_contas, state="readonly", width=26)  # Cria menu suspenso de contas
        combo_contas.current(0)  # Seleciona automaticamente a primeira conta da lista
        combo_contas.pack(side="left", padx=(0, 18))  # Posiciona à esquerda dentro da moldura

        lbl_saldo = tk.Label(frame_conta, text="", font=("Arial", 11, "bold"), bg=self.COR_CARD, fg=self.COR_PRIMARIA)  # Rótulo de saldo
        lbl_saldo.pack(side="left")  # Posiciona ao lado do seletor de contas

        frame_ops = tk.Frame(card, bg=self.COR_CARD, padx=18, pady=6)  # Cria barra para os botões de operações financeiras
        frame_ops.pack(fill="x")  # Estica horizontalmente

        def obter_conta_ativa() -> Conta:  # Função auxiliar que retorna o objeto Conta selecionado no Combobox
            return contas[combo_contas.current()]  # Usa o índice selecionado no Combobox para pegar a conta na lista

        def aplicar_rendimento_poupanca():  # Função que aplica o rendimento mensal caso a conta seja Poupança
            conta = obter_conta_ativa()  # Obtém a conta atualmente selecionada
            if isinstance(conta, ContaPoupanca):  # Confirma se é uma Conta Poupança
                conta.aplicar_rendimento()  # Executa o cálculo de rendimento na classe ContaPoupanca
                self.__persistencia.salvar(self.__banco)  # Salva o novo saldo no arquivo
                messagebox.showinfo(  # Exibe confirmação com o saldo atualizado
                    "Rendimento Aplicado",  # Título do alerta
                    f"Rendimento aplicado! Novo saldo: R$ {conta.saldo:.2f}",  # Mensagem com o novo saldo
                )  # Fecha alerta
                atualizar_tela_conta()  # Atualiza o rótulo de saldo na tela

        btn_rendimento = tk.Button(  # Cria o botão exclusivo de rendimento da poupança
            frame_ops, text="Simular Rendimento", font=("Arial", 9, "bold"), width=18,  # Texto e dimensões
            bg=self.COR_BOTAO_SEC, fg=self.COR_PRIMARIA, activebackground=self.COR_SOMBRA,  # Cores
            relief="flat", cursor="hand2", command=aplicar_rendimento_poupanca,  # Estilo e comando
        )  # Fecha configuração do botão (ele só será exibido se a conta ativa for Poupança)

        def atualizar_tela_conta(event=None):  # Atualiza saldo, botão de rendimento e extrato sempre que mudar a conta ou operar
            conta = obter_conta_ativa()  # Pega a conta ativa no momento
            extra = (  # Monta informação extra do cheque especial caso seja Conta Corrente
                f" | Limite Cheque Esp.: R$ {conta.limite_cheque_especial:.2f}"  # Exibe o limite disponível
                if isinstance(conta, ContaCorrente)  # Condição para Conta Corrente
                else ""  # Não mostra cheque especial se for Poupança
            )  # Fecha texto extra
            lbl_saldo.config(text=f"Saldo: R$ {conta.saldo:.2f}{extra}")  # Atualiza o texto do saldo na tela

            if isinstance(conta, ContaPoupanca):  # Verifica se a conta selecionada é Poupança
                btn_rendimento.grid(row=0, column=3, padx=5, ipady=4)  # Exibe o botão de simular rendimento na coluna 3
            else:  # Se for Conta Corrente
                btn_rendimento.grid_forget()  # Esconde o botão de rendimento

            relatorio = conta.historico.gerar_relatorio()  # Busca a lista de transações formatadas no histórico da conta
            texto_extrato.config(state="normal")  # Libera edição temporária do campo de extrato
            texto_extrato.delete("1.0", tk.END)  # Limpa o extrato anterior
            if relatorio:  # Se houver transações registradas
                texto_extrato.insert(tk.END, "\n".join(relatorio))  # Insere cada transação em uma linha
            else:  # Se a conta ainda não tiver movimentações
                texto_extrato.insert(tk.END, "Nenhuma movimentação registrada.")  # Exibe mensagem informativa
            texto_extrato.config(state="disabled")  # Bloqueia edição novamente

        combo_contas.bind("<<ComboboxSelected>>", atualizar_tela_conta)  # Atualiza a tela automaticamente ao trocar de conta no menu

        def janela_operacao(tipo_op: str):  # Abre pop-up para realizar Depósito, Saque ou Transferência
            pop = tk.Toplevel(self.__root)  # Cria janela secundária
            pop.title(tipo_op)  # Define título com o nome da operação
            altura_pop = 240 if tipo_op == "Transferência" else 195  # Aumenta altura se precisar do campo Conta Destino
            pop.geometry(f"350x{altura_pop}")  # Define tamanho do pop-up
            pop.resizable(False, False)  # Impede redimensionamento
            pop.configure(bg=self.COR_FUNDO)  # Aplica fundo verde claro

            card_op = self.__criar_card_flutuante(largura=300, altura=altura_pop - 40, pai=pop)  # Cria cartão branco no pop-up

            ent_destino = None  # Inicializa referência do campo destino como None
            if tipo_op == "Transferência":  # Se a operação escolhida for Transferência
                tk.Label(card_op, text="ID da conta de destino:", bg=self.COR_CARD, fg=self.COR_TEXTO, font=("Arial", 9, "bold")).pack(pady=(14, 2))  # Rótulo
                ent_destino = tk.Entry(card_op, width=26, bg="#F9FBF9", relief="flat", highlightthickness=1, highlightbackground=self.COR_SOMBRA)  # Campo destino
                ent_destino.pack(ipady=3)  # Posiciona campo destino

            tk.Label(card_op, text="Valor (R$):", bg=self.COR_CARD, fg=self.COR_TEXTO, font=("Arial", 9, "bold")).pack(pady=(14, 2))  # Rótulo Valor
            ent_valor = tk.Entry(card_op, width=26, bg="#F9FBF9", relief="flat", highlightthickness=1, highlightbackground=self.COR_SOMBRA)  # Campo Valor
            ent_valor.pack(ipady=3)  # Posiciona campo Valor
            ent_valor.focus()  # Foca no campo de valor

            def executar():  # Função executada ao clicar em Confirmar
                try:  # Tenta converter o texto digitado em número decimal (float)
                    valor = float(ent_valor.get().strip().replace(",", "."))  # Aceita tanto vírgula quanto ponto decimal
                    if valor <= 0:  # Impede valores zero ou negativos
                        raise ValueError  # Força entrada no bloco except
                except ValueError:  # Captura texto inválido ou valor <= 0
                    messagebox.showerror("Erro", "Digite um número positivo válido (ex: 150.50).", parent=pop)  # Exibe erro
                    return  # Interrompe operação

                conta_atual = obter_conta_ativa()  # Obtém a conta ativa do cliente
                if tipo_op == "Depósito":  # Se for Depósito
                    sucesso = cliente.realizar_operacao(conta_atual, Deposito(valor))  # Executa operação de Depósito
                elif tipo_op == "Saque":  # Se for Saque
                    sucesso = cliente.realizar_operacao(conta_atual, Saque(valor))  # Executa operação de Saque
                else:  # Se for Transferência
                    id_destino = ent_destino.get().strip()  # Lê o ID da conta de destino
                    if id_destino == conta_atual.id:  # Impede transferir para a própria conta de origem
                        messagebox.showerror("Erro", "A conta de destino não pode ser a mesma de origem.", parent=pop)  # Erro
                        return  # Interrompe transferência
                    conta_destino = self.__banco.buscar_conta(id_destino)  # Procura a conta de destino no banco
                    if conta_destino is None:  # Verifica se a conta de destino existe
                        messagebox.showerror("Erro", "Conta de destino não encontrada.", parent=pop)  # Exibe erro
                        return  # Interrompe transferência
                    sucesso = cliente.realizar_operacao(conta_atual, Transferencia(valor, conta_destino))  # Executa transferência

                if sucesso:  # Se a regra de negócio da conta aprovou a operação
                    self.__persistencia.salvar(self.__banco)  # Salva os novos saldos e históricos no disco
                    messagebox.showinfo("Sucesso", f"{tipo_op} de R$ {valor:.2f} realizado com sucesso!")  # Confirma
                    pop.destroy()  # Fecha o pop-up
                    atualizar_tela_conta()  # Atualiza saldo e extrato na tela principal
                else:  # Se a operação foi recusada (saldo insuficiente ou limite de saques atingido)
                    messagebox.showerror(  # Exibe alerta explicativo
                        "Operação Recusada",  # Título
                        "Verifique saldo disponível, limite ou quantidade de saques diários.",  # Mensagem
                        parent=pop,  # Mantém alerta sobre o pop-up
                    )  # Fecha alerta

            tk.Button(  # Cria botão de confirmação da operação financeira
                card_op, text="Confirmar", font=("Arial", 10, "bold"), width=16,  # Texto e dimensões
                bg=self.COR_PRIMARIA, fg="#FFFFFF", relief="flat", cursor="hand2", command=executar,  # Cores e comando
            ).pack(pady=15, ipady=3)  # Posiciona botão

        tk.Button(  # Cria botão Depositar
            frame_ops, text="Depositar", font=("Arial", 9, "bold"), width=16,  # Texto e tamanho
            bg=self.COR_PRIMARIA, fg="#FFFFFF", activebackground=self.COR_PRIMARIA_HOVER,  # Cores
            relief="flat", cursor="hand2", command=lambda: janela_operacao("Depósito"),  # Estilo e comando
        ).grid(row=0, column=0, padx=5, ipady=4)  # Posiciona na coluna 0

        tk.Button(  # Cria botão Sacar
            frame_ops, text="Sacar", font=("Arial", 9, "bold"), width=16,  # Texto e tamanho
            bg=self.COR_PRIMARIA, fg="#FFFFFF", activebackground=self.COR_PRIMARIA_HOVER,  # Cores
            relief="flat", cursor="hand2", command=lambda: janela_operacao("Saque"),  # Estilo e comando
        ).grid(row=0, column=1, padx=5, ipady=4)  # Posiciona na coluna 1

        tk.Button(  # Cria botão Transferir
            frame_ops, text="Transferir", font=("Arial", 9, "bold"), width=16,  # Texto e tamanho
            bg=self.COR_PRIMARIA, fg="#FFFFFF", activebackground=self.COR_PRIMARIA_HOVER,  # Cores
            relief="flat", cursor="hand2", command=lambda: janela_operacao("Transferência"),  # Estilo e comando
        ).grid(row=0, column=2, padx=5, ipady=4)  # Posiciona na coluna 2

        frame_extrato = tk.LabelFrame(  # Cria moldura inferior para exibir o extrato da conta
            card, text="Extrato Bancário", font=("Arial", 9, "bold"),  # Título da moldura
            bg=self.COR_CARD, fg=self.COR_PRIMARIA, padx=10, pady=10,  # Cores e espaçamento
        )  # Fecha configuração da moldura
        frame_extrato.pack(fill="both", expand=True, padx=18, pady=(8, 16))  # Preenche o restante do cartão branco

        texto_extrato = tk.Text(  # Cria área de texto para listar o histórico de operações
            frame_extrato, height=13, state="disabled", font=("Consolas", 9),  # Fonte monoespaçada e somente leitura
            bg="#F9FBF9", fg=self.COR_TEXTO, relief="flat",  # Fundo suave
        )  # Fecha configuração do widget Text
        texto_extrato.pack(fill="both", expand=True)  # Expande por toda a área do extrato

        atualizar_tela_conta()  # Preenche saldo e extrato da primeira conta logo ao abrir a tela do cliente