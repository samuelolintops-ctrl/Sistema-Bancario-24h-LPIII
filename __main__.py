'''
Ponto de entrada principal da aplicação do sistema bancário.
Inicializa a persistência, carrega o banco de dados, instancia a Controladora
e executa a interface gráfica (GUI).
'''

from pathlib import Path

from controladora import Controladora
from gui import SistemaGUI
from persistencia import PersistenciaBanco


def main() -> None:
    '''
    Função principal que orquestra o carregamento dos dados, a Controladora
    e o início da interface gráfica.
    '''
    diretorio_dados = Path(__file__).resolve().parent / "data"
    persistencia = PersistenciaBanco(
        diretorio=str(diretorio_dados), nome_arquivo="banco.pkl"
    )
    banco = persistencia.carregar(nome_banco_padrao="Banco Grêmio")

    # A Controladora orquestra as operações do banco; a interface apenas a chama.
    controladora = Controladora(banco)
    sistema = SistemaGUI(controladora=controladora, persistencia=persistencia)

    try:
        sistema.iniciar()
    except KeyboardInterrupt:
        if persistencia.salvar(banco):
            print("\n\n[!] Interrupção detectada. Dados salvos com segurança.")
        else:
            print("\n\n[!] Interrupção detectada. Não foi possível salvar os dados.")


if __name__ == "__main__":
    main()
