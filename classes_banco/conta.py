from __future__ import annotations
from abc import ABC, abstractmethod
from datetime import date
import math
from typing import List, TYPE_CHECKING

from classes_banco.historico import Historico, Operacao, Rendimento, Saque, Transferencia

if TYPE_CHECKING:
    from classes_banco.usuario import Cliente


def _valor_valido(valor: object) -> bool:
    return (
        isinstance(valor, (int, float))
        and not isinstance(valor, bool)
        and math.isfinite(valor)
        and valor > 0
    )


class Conta(ABC):
    '''
    Classe abstrata que representa uma conta bancária genérica.
    Encapsula os dados fundamentais da conta (agência, id, titular, saldo e histórico)
    como protegidos, permitindo leitura controlada via propriedades.
    '''
    def __init__(
        self,
        id: str,
        titular: Cliente,
        saldo: float = 0.0,
        agencia: str = "0001"
    ):
        if (
            not isinstance(saldo, (int, float))
            or isinstance(saldo, bool)
            or not math.isfinite(saldo)
        ):
            raise ValueError("Saldo inicial deve ser um número finito.")
        self._agencia: str = str(agencia).strip()
        self._id: str = str(id).strip()
        self._titular: Cliente = titular
        self._saldo: float = round(float(saldo), 2)
        self._historico: Historico = Historico()

    @property
    @abstractmethod
    def tipo(self) -> str:
        '''
        Retorna a descrição do tipo da conta (ex: Corrente, Poupança).
        '''
        pass

    @property
    def agencia(self) -> str:
        return self._agencia

    @property
    def id(self) -> str:
        return self._id

    @property
    def titular(self) -> Cliente:
        return self._titular

    @property
    def saldo(self) -> float:
        return self._saldo

    @property
    def historico(self) -> Historico:
        return self._historico

    def depositar(self, valor: float) -> bool:
        '''
        Adiciona um valor positivo e finito ao saldo da conta.
        '''
        if not _valor_valido(valor):
            return False
        valor_arred = round(float(valor), 2)
        if valor_arred <= 0:
            return False
        self._saldo = round(self._saldo + valor_arred, 2)
        return True

    def _debitar(self, valor: float) -> bool:
        '''
        Debita um valor da conta respeitando o saldo disponível, sem contabilizar
        limite de saques diários (usado internamente por saques e transferências).
        '''
        if not _valor_valido(valor):
            return False
        valor_arred = round(float(valor), 2)
        if 0 < valor_arred <= self._saldo:
            self._saldo = round(self._saldo - valor_arred, 2)
            return True
        return False

    def sacar(self, valor: float) -> bool:
        '''
        Retira um valor do saldo da conta, caso haja saldo suficiente.
        '''
        return self._debitar(valor)

    def transferir(self, valor: float, destino: Conta) -> bool:
        '''
        Transfere um valor desta conta para uma conta de destino,
        registrando a operação no histórico de ambas as contas.
        '''
        return Transferencia(valor, destino).executar(self)

    def obter_extrato(self) -> List[Operacao]:
        '''
        Retorna a lista de operações registradas no histórico da conta.
        '''
        return self._historico.transacoes

    def gerar_extrato(self) -> List[str]:
        '''
        Retorna o relatório textual formatado de todas as operações da conta.
        '''
        return self._historico.gerar_relatorio(self)

    def __str__(self) -> str:
        return (
            f"Agência: {self._agencia} | Conta: {self._id} ({self.tipo}) | "
            f"Titular: {self._titular.nome} | Saldo: R$ {self._saldo:.2f}"
        )


class ContaCorrente(Conta):
    '''
    Subclasse de Conta que representa uma Conta Corrente.
    Possui regras específicas de limite de cheque especial e limite de saques diários.
    '''
    def __init__(
        self,
        id: str,
        titular: Cliente,
        saldo: float = 0.0,
        agencia: str = "0001",
        limite_cheque_especial: float = 500.0,
        limite_saques_diarios: int = 3
    ):
        super().__init__(id, titular, saldo, agencia)
        self.__limite_cheque_especial: float = round(float(limite_cheque_especial), 2)
        self.__limite_saques_diarios: int = int(limite_saques_diarios)

    @property
    def tipo(self) -> str:
        return "Corrente"

    @property
    def limite_cheque_especial(self) -> float:
        return self.__limite_cheque_especial

    @property
    def limite_saques_diarios(self) -> int:
        return self.__limite_saques_diarios

    def _debitar(self, valor: float) -> bool:
        '''
        Debita considerando o saldo atual somado ao limite do cheque especial.
        '''
        if not _valor_valido(valor):
            return False
        valor_arred = round(float(valor), 2)
        saldo_disponivel = round(self._saldo + self.__limite_cheque_especial, 2)
        if 0 < valor_arred <= saldo_disponivel:
            self._saldo = round(self._saldo - valor_arred, 2)
            return True
        return False

    def sacar(self, valor: float) -> bool:
        '''
        Sobrescreve o método sacar para considerar o limite de saques realizados
        no dia atual e o saldo somado ao limite do cheque especial.
        '''
        hoje = date.today()
        saques_hoje = sum(
            1
            for op in self._historico.transacoes
            if isinstance(op, Saque) and op.data_hora.date() == hoje
        )
        if saques_hoje >= self.__limite_saques_diarios:
            return False

        return self._debitar(valor)


class ContaPoupanca(Conta):
    '''
    Subclasse de Conta que representa uma Conta Poupança.
    Possui uma taxa de rendimento aplicável sobre o saldo positivo.
    '''
    def __init__(
        self,
        id: str,
        titular: Cliente,
        saldo: float = 0.0,
        agencia: str = "0001",
        taxa_rendimento: float = 0.005
    ):
        super().__init__(id, titular, saldo, agencia)
        self.__taxa_rendimento: float = float(taxa_rendimento)

    @property
    def tipo(self) -> str:
        return "Poupança"

    @property
    def taxa_rendimento(self) -> float:
        return self.__taxa_rendimento

    def aplicar_rendimento(self) -> float:
        '''
        Aplica a taxa de rendimento ao saldo atual (caso seja positivo),
        registra a operação no histórico e retorna o valor creditado.
        '''
        if self._saldo > 0:
            ganho = round(self._saldo * self.__taxa_rendimento, 2)
            if ganho > 0:
                operacao = Rendimento(ganho)
                if operacao.executar(self):
                    return ganho
        return 0.0
