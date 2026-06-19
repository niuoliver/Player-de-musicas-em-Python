from modulo_controle import Controle
from banco_dados import Manager
from modulo_OS import Ferramenta
from modulo_pygame import AudioMixer


# inicialização do banco de dados -----------------------
manager = Manager("player.db")
connection = manager.conectar_bd()
manager.criar_tabelas(connection)

# inicialização da ferramenta de metadados---------------
ferramenta = Ferramenta(bd_manager=manager, connection=connection)

# sincronização do diretório com o banco de dados--------
ferramenta.sincronizaBancoDados()

# inicializa o mixer de audio
mixer = AudioMixer()

# inicializa a aplicação
app = Controle(manager=manager, connection=connection, mixer=mixer)

# -------------------------------------------------------

# Tetes com interface de usuário ------------------------
while True:
    print("\nBem vindo ao projeto SoundWave, um player de músicas open source(de verade...)\n"
          "Escolha uma das opcoes:\n"
          "[1]. Player de musicas\n"
          "[2]. Editor de metadados\n"
          "[0]. Encerrar")
    try:
        op = int(input(" > "))
        if op == 0:
            print("Finalizando programa.")
            break
        elif op == 1:
            app.menu()
        elif op == 2:
            while True:
                print("\nSelecione uma operacao:\n"
                      "[1].editar dados de uma música\n"
                      "[2].visualizar dados do diretorio de musicas\n"
                      "[0].voltar")
                try:
                    op1 = int(input(" > "))
                    if op1 == 0:
                        break
                    elif op1 == 1:
                        ferramenta.editaMetaDados()
                    elif op1 == 2:
                        ferramenta.varrerDiretorio()
                    else:
                        print("Opção inválida")
                except ValueError:
                    print("Insira somente números")

        else:
            print("Opção inválida.")
    except ValueError:
        print("Insira somente números.")
# -------------------------------------------------------

connection.close()
