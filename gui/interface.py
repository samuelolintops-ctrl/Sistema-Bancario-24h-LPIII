from typing import Optional
import tkinter as tk
from tkinter import messagebox

from controladora import Controladora
from persistencia import PersistenciaBanco
from gui.estilos import EstilosMixin
from gui.tela_inicial import TelaInicialMixin
from gui.tela_cadastro import TelaCadastroMixin
from gui.painel_gerente import PainelGerenteMixin
from gui.area_cliente import AreaClienteMixin


class SistemaGUI(
    EstilosMixin,
    TelaInicialMixin,
    TelaCadastroMixin,
    PainelGerenteMixin,
    AreaClienteMixin,
):
    '''
    Janela principal do sistema bancário. As telas ficam em arquivos separados
    (mixins), e esta classe reúne todas, guarda a Controladora e controla o ciclo de vida.
    '''
    def __init__(self, controladora: Controladora, persistencia: PersistenciaBanco):
        self._controladora: Controladora = controladora
        self._persistencia: PersistenciaBanco = persistencia
        self._root: Optional[tk.Tk] = None

    def iniciar(self) -> None:
        self._root = tk.Tk()
        self._root.title(f"{self._controladora.nome_do_banco} - Sistema Bancário 24h")
        self._root.geometry("780x590")
        self._root.resizable(False, False)
        self._root.configure(bg=self.COR_FUNDO)
        self._root.protocol("WM_DELETE_WINDOW", self._sair_sistema)

        self._configurar_estilos_ttk()
        self._tela_menu_inicial()
        self._root.mainloop()

    def _limpar_tela(self) -> None:
        if self._root is None:
            return
        for widget in self._root.winfo_children():
            widget.destroy()

    def _salvar_dados(self, parent: Optional[tk.Misc] = None) -> bool:
        if self._persistencia.salvar(self._controladora.banco):
            return True
        messagebox.showwarning(
            "Aviso de Persistência",
            "A operação foi concluída em memória, mas não foi possível salvar no disco.",
            parent=parent or self._root,
        )
        return False

    def _sair_sistema(self) -> None:
        self._salvar_dados()
        if self._root is not None:
            self._root.destroy()
