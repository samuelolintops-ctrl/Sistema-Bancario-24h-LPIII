import math
import re
from datetime import date, datetime
from typing import List, Optional, Tuple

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

class ErroBanco(Exception):
    '''
    Erro de validação ou de regra de negócio. A mensagem (str(erro)) já está
    escrita para ser exibida diretamente ao usuário.
    '''
    pass


def _saldo_zerado(saldo: float) -> bool:
    return math.isclose(saldo, 0.0, abs_tol=1e-9)


def _saldo_disponivel(conta: Conta) -> float:
    '''Saldo que pode ser retirado (na corrente, inclui o cheque especial).'''
    if isinstance(conta, ContaCorrente):
        return round(conta.saldo + conta.limite_cheque_especial, 2)
    return conta.saldo


class Controladora:
    '''
    Orquestra as operações do banco: cadastro de clientes/gerentes, abertura e
    encerramento de contas, remoção de clientes, depósitos, saques,
    transferências, rendimento, extrato e relatório.
    '''
    def __init__(self, banco: Banco):
        self.__banco: Banco = banco

    @property
    def banco(self) -> Banco:
        return self.__banco

    @property
    def nome_do_banco(self) -> str:
        return self.__banco.nome_do_banco

    @staticmethod
    def validar_texto(valor: Optional[str], campo: str, min_tam: int = 1) -> str:
        texto = "" if valor is None else str(valor).strip()
        if len(texto) < min_tam:
            raise ErroBanco(f"{campo}: informe pelo menos {min_tam} caractere(s).")
        return texto

    @staticmethod
    def validar_cpf(valor: str) -> CPF:
        cpf = CPF(valor)
        if not cpf.validar():
            raise ErroBanco("CPF inválido! Verifique os 11 dígitos.")
        return cpf

    @staticmethod
    def validar_email(valor: Optional[str]) -> str:
        email = "" if valor is None else str(valor).strip()
        if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w{2,}$", email):
            raise ErroBanco("E-mail inválido (exemplo: nome@dominio.com).")
        return email

    @staticmethod
    def validar_data_nascimento(valor: Optional[str]) -> str:
        texto = "" if valor is None else str(valor).strip()
        try:
            data = datetime.strptime(texto, "%d/%m/%Y")
        except ValueError:
            raise ErroBanco("Data inválida! Use o formato DD/MM/AAAA.") from None
        if data > datetime.now():
            raise ErroBanco("A data de nascimento não pode ser no futuro.")
        return texto

    @staticmethod
    def validar_cep(valor: Optional[str]) -> str:
        cep = re.sub(r"\D", "", "" if valor is None else str(valor))
        if len(cep) != 8:
            raise ErroBanco("CEP inválido! Digite os 8 números do CEP.")
        return cep

    @staticmethod
    def validar_uf(valor: Optional[str]) -> str:
        uf = "" if valor is None else str(valor).strip().upper()
        if len(uf) != 2 or not uf.isalpha():
            raise ErroBanco("UF inválida! Digite a sigla com 2 letras (ex: BA).")
        return uf

    @staticmethod
    def validar_valor(valor: object) -> float:
        '''Aceita número ou texto (com vírgula ou ponto). Precisa ser maior que zero.'''
        if isinstance(valor, bool):
            raise ErroBanco("Valor inválido: informe um número.")
        try:
            numero = float(str(valor).strip().replace(",", "."))
        except ValueError:
            raise ErroBanco("Valor inválido: informe um número (ex: 150,50).") from None
        if not math.isfinite(numero) or round(numero, 2) <= 0:
            raise ErroBanco("O valor deve ser um número maior que zero.")
        return round(numero, 2)

    def existe_gerente(self) -> bool:
        return len(self.__banco.gerentes) > 0

    def cpf_ja_cadastrado(self, cpf: str, perfil: Optional[str] = None) -> bool:
        '''perfil: "gerente", "cliente" ou None (qualquer um dos dois).'''
        if perfil == "gerente":
            return self.__banco.buscar_gerente(cpf) is not None
        if perfil == "cliente":
            return self.__banco.buscar_cliente(cpf) is not None
        return self.__banco.buscar_usuario(cpf) is not None

    def existe_conta(self, id_conta: str) -> bool:
        return self.__banco.buscar_conta(id_conta) is not None

    def listar_clientes(self) -> List[Cliente]:
        return self.__banco.clientes

    def listar_contas(self) -> List[Conta]:
        return self.__banco.contas

    def buscar_cliente(self, cpf: str) -> Cliente:
        cliente = self.__banco.buscar_cliente(cpf)
        if cliente is None:
            raise ErroBanco("Cliente não encontrado com este CPF.")
        return cliente

    def buscar_conta(self, id_conta: str) -> Conta:
        conta = self.__banco.buscar_conta(id_conta)
        if conta is None:
            id_txt = "" if id_conta is None else str(id_conta).strip()
            raise ErroBanco(f"Conta '{id_txt}' não encontrada.")
        return conta

    def contas_do_cliente(self, cpf_cliente: str) -> List[Conta]:
        return self.buscar_cliente(cpf_cliente).listar_contas()

    def autenticar(
        self, cpf: str, senha: str
    ) -> Tuple[Optional[Gerente], Optional[Cliente]]:
        '''
        Confere CPF e senha. Devolve (gerente, cliente): cada um só vem preenchido
        se existir um cadastro com aquele perfil e a senha bater. Um mesmo CPF
        pode ter os dois perfis.
        '''
        gerente = self.__banco.buscar_gerente(cpf)
        cliente = self.__banco.buscar_cliente(cpf)
        gerente_ok = gerente if gerente is not None and gerente.autenticar(senha) else None
        cliente_ok = cliente if cliente is not None and cliente.autenticar(senha) else None
        if gerente_ok is None and cliente_ok is None:
            raise ErroBanco("CPF ou senha incorretos.")
        return gerente_ok, cliente_ok

    def __exigir_gerente(self, cpf_gerente: Optional[str]) -> Gerente:
        gerente = self.__banco.buscar_gerente(cpf_gerente) if cpf_gerente else None
        if gerente is None:
            raise ErroBanco("Acesso negado: apenas gerentes podem realizar esta operação.")
        return gerente

    def __validar_dados_usuario(
        self, nome, cpf, email, data_nascimento, senha,
        rua, numero, bairro, cidade, estado, cep,
    ) -> Tuple[str, CPF, str, str, str, Endereco]:
        '''Valida todos os campos comuns a Cliente e Gerente e monta o Endereco.'''
        nome = self.validar_texto(nome, "Nome completo", 3)
        cpf_obj = self.validar_cpf(cpf)
        email = self.validar_email(email)
        data_nascimento = self.validar_data_nascimento(data_nascimento)
        senha = self.validar_texto(senha, "Senha", 3)
        endereco = Endereco(
            self.validar_texto(rua, "Rua", 3),
            self.validar_texto(numero, "Número", 1),
            self.validar_texto(bairro, "Bairro", 2),
            self.validar_texto(cidade, "Cidade", 2),
            self.validar_uf(estado),
            self.validar_cep(cep),
        )
        return nome, cpf_obj, email, data_nascimento, senha, endereco

    def cadastrar_cliente(
        self, cpf_gerente: str, *, nome: str, cpf: str, email: str,
        data_nascimento: str, senha: str, rua: str, numero: str,
        bairro: str, cidade: str, estado: str, cep: str,
    ) -> Cliente:
        '''Cria e registra um novo cliente. Só um gerente pode fazer isso.'''
        gerente = self.__exigir_gerente(cpf_gerente)
        nome, cpf_obj, email, data, senha, endereco = self.__validar_dados_usuario(
            nome, cpf, email, data_nascimento, senha,
            rua, numero, bairro, cidade, estado, cep,
        )
        if self.__banco.buscar_cliente(cpf_obj.numero) is not None:
            raise ErroBanco("Já existe um cliente cadastrado com este CPF.")

        cliente = Cliente(nome, cpf_obj, email, data, senha, endereco)
        if not gerente.cadastrar_cliente(self.__banco, cliente):
            raise ErroBanco("Não foi possível cadastrar o cliente.")
        return cliente

    def cadastrar_gerente(
        self, cpf_gerente: Optional[str], *, nome: str, cpf: str, email: str,
        data_nascimento: str, senha: str, matricula: str, rua: str,
        numero: str, bairro: str, cidade: str, estado: str, cep: str,
    ) -> Gerente:
        '''
        Cria e registra um novo gerente. O primeiro gerente do banco pode ser
        cadastrado sem login (cpf_gerente=None); depois disso, só um gerente
        logado pode cadastrar outro.
        '''
        gerente_responsavel: Optional[Gerente] = None
        if self.existe_gerente():
            gerente_responsavel = self.__exigir_gerente(cpf_gerente)
        nome, cpf_obj, email, data, senha, endereco = self.__validar_dados_usuario(
            nome, cpf, email, data_nascimento, senha,
            rua, numero, bairro, cidade, estado, cep,
        )
        matricula = self.validar_texto(matricula, "Matrícula", 2)
        if self.__banco.buscar_gerente(cpf_obj.numero) is not None:
            raise ErroBanco("Já existe um gerente cadastrado com este CPF.")

        novo_gerente = Gerente(nome, cpf_obj, email, data, senha, endereco, matricula)
        sucesso = (
            gerente_responsavel.cadastrar_gerente(self.__banco, novo_gerente)
            if gerente_responsavel is not None
            else self.__banco.add_gerente(novo_gerente)
        )
        if not sucesso:
            raise ErroBanco("Não foi possível cadastrar o gerente.")
        return novo_gerente

    def abrir_conta(
        self, cpf_gerente: str, cpf_titular: str, id_conta: str, tipo: str
    ) -> Conta:
        '''
        Abre uma conta (corrente ou poupança) para um cliente. A controladora
        valida os dados e delega a abertura ao gerente autenticado.
        '''
        gerente = self.__exigir_gerente(cpf_gerente)
        titular = self.buscar_cliente(cpf_titular)
        id_limpo = self.validar_texto(id_conta, "ID da conta", 2)
        if self.__banco.buscar_conta(id_limpo) is not None:
            raise ErroBanco("Já existe uma conta com este ID. Escolha outro.")

        tipo_normalizado = "" if tipo is None else str(tipo).strip().lower()
        if tipo_normalizado not in ("corrente", "poupanca", "poupança"):
            raise ErroBanco("Tipo de conta inválido. Use corrente ou poupança.")

        conta = gerente.abrir_conta(self.__banco, titular, id_limpo, tipo_normalizado)
        if conta is None:
            raise ErroBanco("Não foi possível abrir a conta.")
        return conta

    def encerrar_conta(self, cpf_gerente: str, id_conta: str) -> Conta:
        '''Encerra uma conta, desde que o saldo esteja zerado.'''
        gerente = self.__exigir_gerente(cpf_gerente)
        conta = self.buscar_conta(id_conta)
        if not _saldo_zerado(conta.saldo):
            raise ErroBanco(
                f"Não foi possível encerrar: a conta {conta.id} ainda tem saldo "
                f"(R$ {conta.saldo:.2f}). O saldo precisa estar zerado."
            )
        if not gerente.encerrar_conta(self.__banco, conta.id):
            raise ErroBanco("Não foi possível encerrar a conta.")
        return conta

    def remover_cliente(self, cpf_gerente: str, cpf_cliente: str) -> Cliente:
        '''
        Remove um cliente e todas as suas contas, desde que todas estejam
        com saldo zerado.
        '''
        gerente = self.__exigir_gerente(cpf_gerente)
        cliente = self.buscar_cliente(cpf_cliente)

        com_saldo = [c for c in cliente.listar_contas() if not _saldo_zerado(c.saldo)]
        if com_saldo:
            ids = ", ".join(c.id for c in com_saldo)
            raise ErroBanco(
                f"Não foi possível remover {cliente.nome}: a(s) conta(s) {ids} "
                "ainda tem(têm) saldo. Todas as contas precisam estar zeradas."
            )

        if not gerente.remover_cliente(self.__banco, cliente.cpf.numero):
            raise ErroBanco("Não foi possível remover o cliente.")
        return cliente

    def __conta_do_cliente(self, cpf_cliente: str, id_conta: str) -> Tuple[Cliente, Conta]:
        cliente = self.buscar_cliente(cpf_cliente)
        conta = self.buscar_conta(id_conta)
        if conta not in cliente.listar_contas():
            raise ErroBanco(f"A conta {conta.id} não pertence a este cliente.")
        return cliente, conta

    def depositar(self, cpf_cliente: str, id_conta: str, valor: object) -> Conta:
        cliente, conta = self.__conta_do_cliente(cpf_cliente, id_conta)
        valor_ok = self.validar_valor(valor)
        if not cliente.realizar_operacao(conta, Deposito(valor_ok)):
            raise ErroBanco("Depósito recusado.")
        return conta

    def sacar(self, cpf_cliente: str, id_conta: str, valor: object) -> Conta:
        cliente, conta = self.__conta_do_cliente(cpf_cliente, id_conta)
        valor_ok = self.validar_valor(valor)
        if not cliente.realizar_operacao(conta, Saque(valor_ok)):
            raise ErroBanco(self.__motivo_saque_recusado(conta))
        return conta

    def transferir(
        self, cpf_cliente: str, id_origem: str, id_destino: str, valor: object
    ) -> Conta:
        '''Transfere da conta de origem (do cliente) para qualquer conta do banco.'''
        cliente, origem = self.__conta_do_cliente(cpf_cliente, id_origem)
        destino = self.__banco.buscar_conta(id_destino)
        if destino is None:
            raise ErroBanco("Conta de destino não encontrada.")
        if destino is origem:
            raise ErroBanco("A conta de destino não pode ser a mesma conta de origem.")
        valor_ok = self.validar_valor(valor)
        if not cliente.realizar_operacao(origem, Transferencia(valor_ok, destino)):
            raise ErroBanco(
                "Transferência não realizada. Saldo insuficiente "
                f"(disponível: R$ {_saldo_disponivel(origem):.2f})."
            )
        return destino

    def aplicar_rendimento(self, cpf_cliente: str, id_conta: str) -> float:
        _cliente, conta = self.__conta_do_cliente(cpf_cliente, id_conta)
        if not isinstance(conta, ContaPoupanca):
            raise ErroBanco("O rendimento só pode ser aplicado em conta poupança.")
        ganho = conta.aplicar_rendimento()
        if ganho <= 0:
            raise ErroBanco(
                "É necessário saldo positivo suficiente na poupança para gerar rendimento."
            )
        return ganho

    def extrato(self, cpf_cliente: str, id_conta: str) -> List[str]:
        _cliente, conta = self.__conta_do_cliente(cpf_cliente, id_conta)
        return conta.gerar_extrato()

    def gerar_relatorio(self, cpf_gerente: str) -> str:
        return self.__exigir_gerente(cpf_gerente).gerar_relatorio_bancario(self.__banco)

    @staticmethod
    def __motivo_saque_recusado(conta: Conta) -> str:
        '''Descobre por que o saque foi recusado, para dar uma mensagem clara.'''
        if isinstance(conta, ContaCorrente):
            hoje = date.today()
            saques_hoje = sum(
                1 for op in conta.obter_extrato()
                if isinstance(op, Saque) and op.data_hora.date() == hoje
            )
            if saques_hoje >= conta.limite_saques_diarios:
                return f"Saque recusado: limite de {conta.limite_saques_diarios} saques diários atingido."
        return (
            "Saque recusado: saldo insuficiente "
            f"(disponível: R$ {_saldo_disponivel(conta):.2f})."
        )