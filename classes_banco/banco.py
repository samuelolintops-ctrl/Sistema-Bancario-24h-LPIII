import math
import re
from typing import List, Optional

from classes_banco.conta import Conta
from classes_banco.usuario import Usuario, Cliente, Gerente


class Banco:
    '''
    Representa a instituição bancária que centraliza o gerenciamento de clientes,
    gerentes e contas. Protege suas coleções internas com atributos privados.
    '''

    def __init__(self, nome_do_banco: str):
        self.__nome_do_banco: str = nome_do_banco
        self.__clientes: List[Cliente] = []
        self.__gerentes: List[Gerente] = []
        self.__contas: List[Conta] = []

    @property
    def nome_do_banco(self) -> str:
        return self.__nome_do_banco

    @property
    def clientes(self) -> List[Cliente]:
        return list(self.__clientes)

    @property
    def gerentes(self) -> List[Gerente]:
        return list(self.__gerentes)

    @property
    def contas(self) -> List[Conta]:
        return list(self.__contas)

    def add_cliente(self, cliente: Cliente) -> bool:
        if not isinstance(cliente, Cliente) or not cliente.cpf.validar():
            return False

        # Verifica duplicidade apenas entre clientes
        if self.buscar_cliente(cliente.cpf.numero) is not None:
            return False

        self.__clientes.append(cliente)
        return True

    def add_gerente(self, gerente: Gerente) -> bool:
        if not isinstance(gerente, Gerente) or not gerente.cpf.validar():
            return False

        # Verifica duplicidade apenas entre gerentes
        if self.buscar_gerente(gerente.cpf.numero) is not None:
            return False

        self.__gerentes.append(gerente)
        return True

    def add_conta(self, conta: Conta) -> bool:
        '''
        Registra uma nova conta no banco caso o ID seja válido, ainda não exista
        e o titular esteja cadastrado como cliente.
        '''
        if not isinstance(conta, Conta) or not conta.id.strip():
            return False

        if conta.titular not in self.__clientes:
            return False

        if self.buscar_conta(conta.id) is not None:
            return False

        self.__contas.append(conta)
        return True

    def remover_cliente(self, cpf: str) -> bool:
        '''
        Remove um cliente do banco, junto com todas as suas contas, desde que o
        cliente exista e todas as suas contas estejam com saldo zerado.
        '''
        cliente = self.buscar_cliente(cpf)
        if cliente is None:
            return False

        if any(not math.isclose(conta.saldo, 0.0, abs_tol=1e-9) for conta in cliente.contas):
            return False

        for conta in list(cliente.contas):
            if conta in self.__contas:
                self.__contas.remove(conta)
            cliente.remover_conta(conta)
        self.__clientes.remove(cliente)
        return True

    def remover_conta(self, id_conta: str) -> bool:
        '''
        Remove uma conta do banco e desvincula-a do cliente titular,
        caso ela exista e seu saldo esteja zerado.
        '''
        conta = self.buscar_conta(id_conta)
        if conta is not None and math.isclose(conta.saldo, 0.0, abs_tol=1e-9):
            self.__contas.remove(conta)
            conta.titular.remover_conta(conta)
            return True
        return False

    def buscar_usuario(self, cpf: str) -> Optional[Usuario]:
        '''
        Busca e retorna um usuário (Cliente ou Gerente) pelo número do CPF.
        '''
        cliente = self.buscar_cliente(cpf)
        if cliente is not None:
            return cliente
        return self.buscar_gerente(cpf)

    def buscar_conta(self, id_conta: str) -> Optional[Conta]:
        '''
        Busca e retorna uma conta bancária pelo seu identificador (ID).
        '''
        if not isinstance(id_conta, str):
            return None
        id_limpo = id_conta.strip()
        if not id_limpo:
            return None

        for conta in self.__contas:
            if conta.id == id_limpo:
                return conta
        return None

    def buscar_cliente(self, cpf: str) -> Optional[Cliente]:
        '''
        Busca e retorna um Cliente pelo número do CPF.
        '''
        if not isinstance(cpf, str):
            return None
        cpf_limpo = re.sub(r'\D', '', cpf)
        if not cpf_limpo:
            return None

        for cliente in self.__clientes:
            if cliente.cpf.numero == cpf_limpo:
                return cliente
        return None

    def buscar_gerente(self, cpf: str) -> Optional[Gerente]:
        '''
        Busca e retorna um Gerente pelo número do CPF.
        '''
        if not isinstance(cpf, str):
            return None
        cpf_limpo = re.sub(r'\D', '', cpf)
        if not cpf_limpo:
            return None

        for gerente in self.__gerentes:
            if gerente.cpf.numero == cpf_limpo:
                return gerente
        return None
