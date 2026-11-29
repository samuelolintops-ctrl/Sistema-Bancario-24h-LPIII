from typing import Optional
import tkinter as tk
from tkinter import ttk


class EstilosMixin:
    '''
    Aparência da interface: paleta de cores, estilos ttk e componentes visuais (card, popup, cabeçalho).
    '''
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

    def _configurar_estilos_ttk(self) -> None:
        style = ttk.Style(self._root)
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
        if self._root is not None:
            self._root.option_add("*TCombobox*Listbox.background", self.COR_CARD)
            self._root.option_add("*TCombobox*Listbox.foreground", self.COR_TEXTO)
            self._root.option_add("*TCombobox*Listbox.selectBackground", self.COR_PRIMARIA)
            self._root.option_add("*TCombobox*Listbox.selectForeground", self.COR_BRANCO)
            self._root.option_add("*Entry.selectBackground", self.COR_PRIMARIA)
            self._root.option_add("*Entry.selectForeground", self.COR_BRANCO)
            self._root.option_add("*Text.selectBackground", self.COR_PRIMARIA)
            self._root.option_add("*Text.selectForeground", self.COR_BRANCO)

    def _criar_card_flutuante(
        self, largura: int, altura: int, pai: Optional[tk.Misc] = None
    ) -> tk.Frame:
        container = pai if pai is not None else self._root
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

    def _criar_popup_modal(self, titulo: str, largura: int, altura: int) -> tk.Toplevel:
        pop = tk.Toplevel(self._root)
        pop.title(titulo)
        pop.geometry(f"{largura}x{altura}")
        pop.resizable(False, False)
        pop.configure(bg=self.COR_FUNDO)
        if self._root is not None:
            pop.transient(self._root)
        pop.update_idletasks()
        try:
            pop.wait_visibility()
            pop.grab_set()
        except tk.TclError:
            pass
        pop.focus_force()
        pop.bind("<Escape>", lambda _event: pop.destroy())
        return pop

    def _criar_cabecalho(self, texto: str) -> None:
        topo = tk.Frame(self._root, bg=self.COR_CABECALHO, padx=20, pady=12)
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
            command=self._tela_menu_inicial,
        ).pack(side="right")

        # Faixa de destaque em azul celeste/royal (identidade tricolor)
        tk.Frame(self._root, bg=self.COR_PRIMARIA, height=4).pack(fill="x")
