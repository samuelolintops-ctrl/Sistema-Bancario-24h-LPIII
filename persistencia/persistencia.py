import os
import pickle
import sys
from pathlib import Path

from classes_banco import Banco


class PersistenciaBanco:
    '''
    Gerencia a persistência de dados do sistema bancário utilizando o módulo pickle.
    Salva (de forma atômica) e carrega a instância completa do Banco no diretório 'data'.
    '''
    def __init__(
        self,
        diretorio: str = "data",
        nome_arquivo: str = "banco.pkl"
    ):
        self.__diretorio: Path = Path(diretorio)
        self.__caminho_arquivo: Path = self.__diretorio / nome_arquivo
        self.__garantir_diretorio()

    @property
    def caminho_arquivo(self) -> Path:
        return self.__caminho_arquivo

    def __garantir_diretorio(self) -> None:
        '''
        Cria o diretório de dados caso ele ainda não exista no sistema de arquivos.
        '''
        self.__diretorio.mkdir(parents=True, exist_ok=True)

    def salvar(self, banco: Banco) -> bool:
        '''
        Serializa e salva de forma atômica o objeto Banco (com seus clientes,
        gerentes, contas e históricos) no arquivo binário configurado.
        '''
        if not isinstance(banco, Banco):
            return False

        caminho_temp = self.__caminho_arquivo.with_name(
            f"{self.__caminho_arquivo.name}.tmp"
        )
        try:
            self.__garantir_diretorio()
            with open(caminho_temp, "wb") as arquivo:
                pickle.dump(banco, arquivo, protocol=pickle.HIGHEST_PROTOCOL)
                arquivo.flush()
                os.fsync(arquivo.fileno())
            os.replace(caminho_temp, self.__caminho_arquivo)
            return True
        except (OSError, pickle.PickleError):
            try:
                if caminho_temp.exists():
                    caminho_temp.unlink()
            except OSError:
                pass
            return False

    def carregar(self, nome_banco_padrao: str = "Banco Python") -> Banco:
        '''
        Carrega e retorna a instância do Banco salva no arquivo binário.
        Caso o arquivo não exista ou esteja corrompido/incompatível, faz backup
        do arquivo problemático (se existir) e retorna uma nova instância vazia.
        '''
        if not self.__caminho_arquivo.exists():
            return Banco(nome_banco_padrao)

        try:
            with open(self.__caminho_arquivo, "rb") as arquivo:
                objeto = pickle.load(arquivo)
                if isinstance(objeto, Banco):
                    return objeto
        except (
            OSError,
            EOFError,
            pickle.PickleError,
            AttributeError,
            ModuleNotFoundError,
            ValueError,
        ) as erro:
            print(
                f"[!] Aviso: falha ao carregar '{self.__caminho_arquivo}' ({erro}). "
                "Um novo banco será inicializado.",
                file=sys.stderr,
            )
            try:
                caminho_backup = self.__caminho_arquivo.with_name(
                    f"{self.__caminho_arquivo.name}.bak"
                )
                os.replace(self.__caminho_arquivo, caminho_backup)
            except OSError:
                pass

        return Banco(nome_banco_padrao)

    def limpar_dados(self) -> bool:
        '''
        Remove o arquivo de persistência do diretório 'data', caso exista.
        '''
        try:
            if self.__caminho_arquivo.exists():
                self.__caminho_arquivo.unlink()
                return True
        except OSError:
            pass
        return False
