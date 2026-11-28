import math
import os
import re
from datetime import datetime
from typing import Dict, Optional

from classes_banco import (
    CPF,
    Cliente,
    Gerente,
    Conta,
    ContaCorrente,
    ContaPoupanca,
)
from controladora import Controladora, ErroBanco
from persistencia import PersistenciaBanco


class SistemaCLI:
    '''
    Gerencia a interface de linha de comando (CLI) do sistema bancário.
    Controla a exibição de menus, captura e validação rigorosa de entradas
    e fluxo de navegação entre clientes e gerentes.
    '''
    def __init__(self, controladora: Controladora, persistencia: PersistenciaBanco):
        self.__controladora: Controladora = controladora
        self.__persistencia: PersistenciaBanco = persistencia

    def __limpar_tela(self) -> None:
        '''
        Limpa o terminal de acordo com o sistema operacional.
        '''
        os.system("cls" if os.name == "nt" else "clear")

    def __pausar(self) -> None:
        '''
        Aguarda o usuário pressionar ENTER antes de continuar.
        '''
        input("\nPressione ENTER para continuar...")

    def __salvar_dados(self) -> bool:
        '''
        Persiste o estado atual do banco e alerta o usuário em caso de falha.
        '''
        if self.__persistencia.salvar(self.__controladora.banco):
            return True
        print(
            "\n[!] Aviso: a operação foi concluída em memória, "
            "mas não foi possível salvar os dados no disco."
        )
        return False

    # =========================================================================
    # MÉTODOS AUXILIARES DE VALIDAÇÃO DE ENTRADA
    # =========================================================================

    def __ler_texto_obrigatorio(self, mensagem: str, min_tam: int = 1) -> str:
        '''
        Solicita uma string em loop até que o usuário digite um valor não vazio
        e com o tamanho mínimo exigido.
        '''
        while True:
            valor = input(mensagem).strip()
            if len(valor) >= min_tam:
                return valor
            print(f"  [!] Entrada inválida. Preencha com pelo menos {min_tam} caractere(s).")

    def __ler_cpf_valido(
        self,
        verificar_duplicidade: bool = True,
        perfil: Optional[str] = None,
    ) -> Optional[CPF]:
        '''
        Solicita o CPF em loop até que seja matematicamente válido (ou permite cancelar com 0).
        Quando 'perfil' é 'gerente' ou 'cliente', verifica duplicidade apenas no respectivo perfil.
        '''
        while True:
            entrada = input("CPF (11 dígitos ou '0' para cancelar): ").strip()
            if entrada == "0":
                return None

            cpf_obj = CPF(entrada)
            if not cpf_obj.validar():
                print("  [!] CPF inválido! Verifique os 11 dígitos e tente novamente.")
                continue

            if verificar_duplicidade:
                if self.__controladora.cpf_ja_cadastrado(cpf_obj.numero, perfil):
                    rotulo = perfil if perfil in ("gerente", "cliente") else "usuário"
                    print(f"  [!] Já existe um {rotulo} cadastrado com este CPF.")
                    continue

            return cpf_obj

    def __ler_email_valido(self) -> str:
        '''
        Solicita um e-mail em loop até que atenda ao formato padrão usuario@dominio.com.
        '''
        padrao = r"^[\w\.-]+@[\w\.-]+\.\w{2,}$"
        while True:
            email = input("E-mail: ").strip()
            if re.match(padrao, email):
                return email
            print("  [!] Formato de e-mail inválido (exemplo: nome@dominio.com).")

    def __ler_data_valida(self) -> str:
        '''
        Solicita uma data de nascimento válida no formato DD/MM/AAAA e que não seja futura.
        '''
        while True:
            data_str = input("Data de nascimento (DD/MM/AAAA): ").strip()
            try:
                data_obj = datetime.strptime(data_str, "%d/%m/%Y")
                if data_obj > datetime.now():
                    print("  [!] A data de nascimento não pode ser no futuro.")
                    continue
                return data_str
            except ValueError:
                print("  [!] Data inválida! Use exatamente o formato DD/MM/AAAA.")

    def __ler_cep_valido(self) -> str:
        '''
        Solicita um CEP em loop até que contenha exatamente 8 dígitos numéricos.
        '''
        while True:
            cep = re.sub(r"\D", "", input("CEP (8 dígitos): ").strip())
            if len(cep) == 8:
                return cep
            print("  [!] CEP inválido! Digite os 8 números do CEP.")

    def __ler_uf_valida(self) -> str:
        '''
        Solicita a sigla do estado (UF) com 2 letras.
        '''
        while True:
            uf = input("Estado (UF - 2 letras): ").strip().upper()
            if len(uf) == 2 and uf.isalpha():
                return uf
            print("  [!] UF inválida! Digite a sigla com 2 letras (ex: BA, SP, RJ).")

    def __ler_valor_monetario(self, mensagem: str) -> float:
        '''
        Solicita um valor numérico positivo e finito (arredondado para 2 casas decimais)
        para transações financeiras.
        '''
        while True:
            entrada = input(mensagem).strip().replace(",", ".")
            try:
                valor = float(entrada)
                if math.isfinite(valor) and round(valor, 2) > 0:
                    return round(valor, 2)
                print("  [!] O valor deve ser um número positivo e finito maior que zero.")
            except ValueError:
                print("  [!] Digite um número válido (ex: 150.50).")

    def __ler_dados_endereco(self) -> Dict[str, str]:
        '''
        Solicita e valida todos os campos do endereço residencial.
        Devolve os textos em um dicionário (a Controladora é quem cria o Endereco).
        '''
        print("\n--- Dados de Endereço ---")
        rua = self.__ler_texto_obrigatorio("Rua/Logradouro: ", min_tam=3)
        numero = self.__ler_texto_obrigatorio("Número (ou 'S/N'): ", min_tam=1)
        bairro = self.__ler_texto_obrigatorio("Bairro: ", min_tam=2)
        cidade = self.__ler_texto_obrigatorio("Cidade: ", min_tam=2)
        estado = self.__ler_uf_valida()
        cep = self.__ler_cep_valido()
        return {
            "rua": rua,
            "numero": numero,
            "bairro": bairro,
            "cidade": cidade,
            "estado": estado,
            "cep": cep,
        }

    # =========================================================================
    # MENU INICIAL E LOGIN
    # =========================================================================

    def iniciar(self) -> None:
        '''
        Inicia o loop principal da interface de linha de comando.
        '''
        while True:
            self.__limpar_tela()
            sem_gerentes = not self.__controladora.existe_gerente()

            print("==========================================")
            print(f"   BEM-VINDO AO {self.__controladora.nome_do_banco.upper()}")
            print("==========================================")
            print("1. Login (Cliente / Gerente)")
            if sem_gerentes:
                print("2. Cadastrar Primeiro Gerente")
            print("0. Sair do Sistema")
            print("------------------------------------------")
            opcao = input("Escolha uma opção: ").strip()

            if opcao == "1":
                self.__tela_login()
            elif opcao == "2" and sem_gerentes:
                self.__tela_cadastro_gerente(gerente_responsavel=None)
            elif opcao == "0":
                if self.__salvar_dados():
                    print("\nDados salvos. Encerrando o sistema...")
                else:
                    print("\nEncerrando o sistema...")
                break
            else:
                print("\n[!] Opção inválida.")
                self.__pausar()

    def __tela_login(self) -> None:
        '''
        Realiza a autenticação do usuário via CPF e senha, suportando CPFs que
        possuam tanto perfil de Gerente quanto de Cliente.
        '''
        self.__limpar_tela()
        print("=== AUTENTICAÇÃO DE USUÁRIO ===")
        cpf_str = self.__ler_texto_obrigatorio("CPF: ")
        senha = self.__ler_texto_obrigatorio("Senha: ")

        try:
            gerente, cliente = self.__controladora.autenticar(cpf_str, senha)
        except ErroBanco as erro:
            print(f"\n[!] {erro}")
            self.__pausar()
            return

        gerente_ok = gerente is not None
        cliente_ok = cliente is not None

        if gerente_ok and cliente_ok and gerente is not None and cliente is not None:
            print("\nEste CPF possui cadastro de Gerente e de Cliente.")
            while True:
                escolha = input("Deseja entrar como [1] Gerente ou [2] Cliente? ").strip()
                if escolha == "1":
                    self.__menu_gerente(gerente)
                    return
                if escolha == "2":
                    self.__menu_cliente(cliente)
                    return
                print("  [!] Opção inválida! Digite 1 para Gerente ou 2 para Cliente.")
        elif gerente_ok and gerente is not None:
            self.__menu_gerente(gerente)
        elif cliente is not None:
            self.__menu_cliente(cliente)

    def __tela_cadastro_gerente(self, gerente_responsavel: Optional[Gerente] = None) -> None:
        '''
        Cadastra o primeiro gerente (quando ainda não há nenhum) ou permite que
        um gerente autenticado cadastre outro gerente.
        '''
        if gerente_responsavel is None and self.__controladora.existe_gerente():
            print(
                "\n[!] Acesso negado: já existe gerente cadastrado. "
                "Faça login como gerente para cadastrar outro."
            )
            self.__pausar()
            return

        self.__limpar_tela()
        titulo = (
            "=== CADASTRAR NOVO GERENTE ==="
            if gerente_responsavel is not None
            else "=== CADASTRO DO PRIMEIRO GERENTE ==="
        )
        print(titulo)
        cpf_obj = self.__ler_cpf_valido(verificar_duplicidade=True, perfil="gerente")
        if cpf_obj is None:
            return

        nome = self.__ler_texto_obrigatorio("Nome completo: ", min_tam=3)
        email = self.__ler_email_valido()
        data_nasc = self.__ler_data_valida()
        matricula = self.__ler_texto_obrigatorio("Matrícula funcional: ", min_tam=2)
        senha = self.__ler_texto_obrigatorio("Defina uma senha (mín. 3 caracteres): ", min_tam=3)
        endereco = self.__ler_dados_endereco()

        try:
            novo_gerente = self.__controladora.cadastrar_gerente(
                gerente_responsavel.cpf.numero if gerente_responsavel is not None else None,
                nome=nome,
                cpf=cpf_obj.numero,
                email=email,
                data_nascimento=data_nasc,
                senha=senha,
                matricula=matricula,
                **endereco,
            )
            self.__salvar_dados()
            print(f"\n[✓] Gerente {novo_gerente.nome} cadastrado com sucesso!")
        except ErroBanco as erro:
            print(f"\n[!] {erro}")
        self.__pausar()

    # =========================================================================
    # FLUXO DO GERENTE
    # =========================================================================

    def __menu_gerente(self, gerente: Gerente) -> None:
        '''
        Exibe o menu de operações administrativas exclusivas do Gerente.
        '''
        while True:
            self.__limpar_tela()
            print(f"=== PAINEL DO GERENTE: {gerente.nome} (Matrícula: {gerente.matricula}) ===")
            print("1. Cadastrar Novo Cliente")
            print("2. Abrir Conta para Cliente")
            print("3. Encerrar Conta")
            print("4. Gerar Relatório Bancário")
            print("5. Remover Cliente")
            print("6. Cadastrar Novo Gerente")
            print("0. Desconectar (Logout)")
            print("------------------------------------------")
            opcao = input("Escolha uma opção: ").strip()

            if opcao == "1":
                self.__acao_cadastrar_cliente(gerente)
            elif opcao == "2":
                self.__acao_abrir_conta(gerente)
            elif opcao == "3":
                self.__acao_encerrar_conta(gerente)
            elif opcao == "4":
                self.__limpar_tela()
                try:
                    print(self.__controladora.gerar_relatorio(gerente.cpf.numero))
                except ErroBanco as erro:
                    print(f"\n[!] {erro}")
                self.__pausar()
            elif opcao == "5":
                self.__acao_remover_cliente(gerente)
            elif opcao == "6":
                self.__tela_cadastro_gerente(gerente_responsavel=gerente)
            elif opcao == "0":
                break
            else:
                print("\n[!] Opção inválida.")
                self.__pausar()

    def __acao_cadastrar_cliente(self, gerente: Gerente) -> None:
        '''
        Coleta e valida os dados no terminal para o gerente cadastrar um novo cliente.
        '''
        self.__limpar_tela()
        print("=== CADASTRAR NOVO CLIENTE ===")
        cpf_obj = self.__ler_cpf_valido(verificar_duplicidade=True, perfil="cliente")
        if cpf_obj is None:
            return

        nome = self.__ler_texto_obrigatorio("Nome completo: ", min_tam=3)
        email = self.__ler_email_valido()
        data_nasc = self.__ler_data_valida()
        senha = self.__ler_texto_obrigatorio("Senha inicial (mín. 3 caracteres): ", min_tam=3)
        endereco = self.__ler_dados_endereco()

        try:
            novo_cliente = self.__controladora.cadastrar_cliente(
                gerente.cpf.numero,
                nome=nome,
                cpf=cpf_obj.numero,
                email=email,
                data_nascimento=data_nasc,
                senha=senha,
                **endereco,
            )
            self.__salvar_dados()
            print(f"\n[✓] Cliente {novo_cliente.nome} cadastrado com sucesso!")
        except ErroBanco as erro:
            print(f"\n[!] {erro}")
        self.__pausar()

    def __acao_remover_cliente(self, gerente: Gerente) -> None:
        '''
        Solicita o CPF e remove o cliente (e suas contas) caso todas estejam com saldo zerado.
        '''
        self.__limpar_tela()
        print("=== REMOVER CLIENTE ===")
        cpf_str = self.__ler_texto_obrigatorio("Informe o CPF do cliente a remover: ")
        try:
            cliente = self.__controladora.buscar_cliente(cpf_str)
        except ErroBanco as erro:
            print(f"\n[!] {erro}")
            self.__pausar()
            return

        confirmacao = input(f"Remover {cliente.nome} e todas as suas contas? (s/n): ").strip().lower()
        if confirmacao != "s":
            print("\nOperação cancelada.")
            self.__pausar()
            return

        try:
            self.__controladora.remover_cliente(gerente.cpf.numero, cliente.cpf.numero)
            self.__salvar_dados()
            print(f"\n[✓] Cliente {cliente.nome} removido com sucesso!")
        except ErroBanco as erro:
            print(f"\n[!] {erro}")
        self.__pausar()

    def __acao_abrir_conta(self, gerente: Gerente) -> None:
        '''
        Coleta o CPF do cliente e valida o ID e o tipo de conta para abertura pelo gerente.
        '''
        self.__limpar_tela()
        print("=== ABRIR NOVA CONTA ===")
        cpf_str = self.__ler_texto_obrigatorio("Informe o CPF do cliente titular: ")
        try:
            cliente = self.__controladora.buscar_cliente(cpf_str)
        except ErroBanco as erro:
            print(f"\n[!] {erro}")
            self.__pausar()
            return

        while True:
            id_conta = self.__ler_texto_obrigatorio("Número/ID da nova conta (ex: 1001-X): ", min_tam=2)
            if not self.__controladora.existe_conta(id_conta):
                break
            print("  [!] Já existe uma conta com este ID. Escolha outro.")

        while True:
            print("Tipo de Conta: [1] Corrente | [2] Poupança")
            tipo_op = input("Escolha o tipo (1 ou 2): ").strip()
            if tipo_op in ("1", "2"):
                tipo_str = "corrente" if tipo_op == "1" else "poupanca"
                break
            print("  [!] Opção inválida! Digite 1 para Corrente ou 2 para Poupança.")

        try:
            nova_conta = self.__controladora.abrir_conta(
                gerente.cpf.numero, cliente.cpf.numero, id_conta, tipo_str
            )
            self.__salvar_dados()
            print(f"\n[✓] Conta {nova_conta.id} ({nova_conta.tipo}) aberta para {cliente.nome}!")
        except ErroBanco as erro:
            print(f"\n[!] {erro}")
        self.__pausar()

    def __acao_encerrar_conta(self, gerente: Gerente) -> None:
        '''
        Solicita o ID da conta e realiza o encerramento caso o saldo seja zero.
        '''
        self.__limpar_tela()
        print("=== ENCERRAR CONTA BANCÁRIA ===")
        id_conta = self.__ler_texto_obrigatorio("Informe o ID da conta a ser encerrada: ")

        try:
            self.__controladora.encerrar_conta(gerente.cpf.numero, id_conta)
            self.__salvar_dados()
            print(f"\n[✓] Conta {id_conta} encerrada com sucesso!")
        except ErroBanco as erro:
            print(f"\n[!] {erro}")
        self.__pausar()

    # =========================================================================
    # FLUXO DO CLIENTE
    # =========================================================================

    def __menu_cliente(self, cliente: Cliente) -> None:
        '''
        Exibe o menu de seleção de contas e operações financeiras do Cliente.
        '''
        contas_iniciais = self.__controladora.contas_do_cliente(cliente.cpf.numero)
        conta_ativa: Optional[Conta] = contas_iniciais[0] if contas_iniciais else None

        while True:
            self.__limpar_tela()
            print(f"=== ÁREA DO CLIENTE: {cliente.nome} (CPF: {cliente.cpf}) ===")
            if conta_ativa is not None:
                extra = (
                    f" | Limite Cheque Esp.: R$ {conta_ativa.limite_cheque_especial:.2f}"
                    if isinstance(conta_ativa, ContaCorrente)
                    else ""
                )
                print(
                    f"Conta Selecionada: [{conta_ativa.id}] ({conta_ativa.tipo}) | "
                    f"Saldo: R$ {conta_ativa.saldo:.2f}{extra}"
                )
            else:
                print("Conta Selecionada: Nenhuma conta vinculada.")
            print("------------------------------------------")
            print("1. Listar / Trocar Conta Ativa")
            print("2. Realizar Depósito")
            print("3. Realizar Saque")
            print("4. Realizar Transferência")
            print("5. Consultar Extrato")
            if isinstance(conta_ativa, ContaPoupanca):
                print("6. Aplicar Rendimento da Poupança")
            print("0. Desconectar (Logout)")
            print("------------------------------------------")
            opcao = input("Escolha uma opção: ").strip()

            if opcao == "1":
                conta_ativa = self.__acao_selecionar_conta(cliente, conta_ativa)
            elif opcao in ("2", "3", "4", "5", "6") and conta_ativa is None:
                print("\n[!] Você não possui uma conta selecionada. Solicite abertura ao gerente.")
                self.__pausar()
            elif opcao == "2" and conta_ativa is not None:
                self.__acao_depositar(cliente, conta_ativa)
            elif opcao == "3" and conta_ativa is not None:
                self.__acao_sacar(cliente, conta_ativa)
            elif opcao == "4" and conta_ativa is not None:
                self.__acao_transferir(cliente, conta_ativa)
            elif opcao == "5" and conta_ativa is not None:
                self.__acao_extrato(cliente, conta_ativa)
            elif opcao == "6" and isinstance(conta_ativa, ContaPoupanca):
                try:
                    ganho = self.__controladora.aplicar_rendimento(
                        cliente.cpf.numero, conta_ativa.id
                    )
                    self.__salvar_dados()
                    print(
                        f"\n[✓] Rendimento de R$ {ganho:.2f} aplicado! "
                        f"Novo saldo: R$ {conta_ativa.saldo:.2f}"
                    )
                except ErroBanco as erro:
                    print(f"\n[!] {erro}")
                self.__pausar()
            elif opcao == "0":
                break
            else:
                print("\n[!] Opção inválida.")
                self.__pausar()

    def __acao_selecionar_conta(
        self,
        cliente: Cliente,
        conta_atual: Optional[Conta]
    ) -> Optional[Conta]:
        '''
        Lista as contas do cliente e permite alternar a conta ativa.
        '''
        self.__limpar_tela()
        print("=== MINHAS CONTAS ===")
        contas = self.__controladora.contas_do_cliente(cliente.cpf.numero)
        if not contas:
            print("Você ainda não possui contas abertas.")
            self.__pausar()
            return None

        for idx, c in enumerate(contas, start=1):
            print(f"[{idx}] {c}")

        while True:
            escolha = input("\nDigite o número da conta para selecioná-la (ou ENTER para manter): ").strip()
            if escolha == "":
                return conta_atual
            if escolha.isdigit():
                indice = int(escolha) - 1
                if 0 <= indice < len(contas):
                    return contas[indice]
            print("  [!] Número inválido. Escolha uma das opções listadas.")

    def __acao_depositar(self, cliente: Cliente, conta: Conta) -> None:
        '''
        Executa uma operação de depósito na conta ativa do cliente.
        '''
        valor = self.__ler_valor_monetario("\nValor do depósito: R$ ")
        try:
            self.__controladora.depositar(cliente.cpf.numero, conta.id, valor)
            self.__salvar_dados()
            print(f"\n[✓] Depósito de R$ {valor:.2f} realizado com sucesso!")
        except ErroBanco as erro:
            print(f"\n[!] {erro}")
        self.__pausar()

    def __acao_sacar(self, cliente: Cliente, conta: Conta) -> None:
        '''
        Executa uma operação de saque na conta ativa do cliente.
        '''
        valor = self.__ler_valor_monetario("\nValor do saque: R$ ")
        try:
            self.__controladora.sacar(cliente.cpf.numero, conta.id, valor)
            self.__salvar_dados()
            print(f"\n[✓] Saque de R$ {valor:.2f} realizado com sucesso!")
        except ErroBanco as erro:
            print(f"\n[!] {erro}")
        self.__pausar()

    def __acao_transferir(self, cliente: Cliente, conta_origem: Conta) -> None:
        '''
        Executa uma operação de transferência da conta ativa para outra conta do banco.
        '''
        id_destino = self.__ler_texto_obrigatorio("\nInforme o ID da conta de destino: ")
        valor = self.__ler_valor_monetario("Valor da transferência: R$ ")
        try:
            conta_destino = self.__controladora.transferir(
                cliente.cpf.numero, conta_origem.id, id_destino, valor
            )
            self.__salvar_dados()
            print(
                f"\n[✓] Transferência de R$ {valor:.2f} para {conta_destino.titular.nome} "
                f"(Conta {conta_destino.id}) realizada com sucesso!"
            )
        except ErroBanco as erro:
            print(f"\n[!] {erro}")
        self.__pausar()

    def __acao_extrato(self, cliente: Cliente, conta: Conta) -> None:
        '''
        Exibe no terminal o histórico detalhado de operações e o saldo atual da conta.
        '''
        self.__limpar_tela()
        print(f"=== EXTRATO BANCÁRIO - CONTA {conta.id} ({conta.tipo}) ===")
        print(f"Titular: {conta.titular.nome}")
        print("------------------------------------------")
        relatorio = self.__controladora.extrato(cliente.cpf.numero, conta.id)
        if not relatorio:
            print("Nenhuma movimentação registrada.")
        else:
            for linha in relatorio:
                print(linha)
        print("------------------------------------------")
        print(f"SALDO ATUAL: R$ {conta.saldo:.2f}")
        self.__pausar()