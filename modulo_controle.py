from banco_dados import Manager
from modulo_pygame import AudioMixer

# Objeto música -> carregado com informações do banco de dados.


class Musica:
    def __init__(self, id, nome, duracao, autor, album, caminho):
        self.id = id
        self.nome = nome
        self.duracao = duracao
        self.autor = autor
        self.album = album
        self.caminho = caminho


# Objeto playlist -> carregada com objetos música
class Playlist:
    def __init__(self, manager: Manager, connection):
        self.lista = []
        self.manager = manager
        self.connection = connection

    # Carrega uma playlist na memoria RAM com informações do banco de dados.
    def carregarPlaylist(self, id_playlist):
        try:
            musicas = self.manager.listar_musicas_playlist(
                self.connection, id_playlist)

            for musica in musicas:
                tempo_segundos = int(musica['duracao'])
                tempo_formatado = f"{tempo_segundos // 60}:{tempo_segundos % 60:02d}"
                nova_musica = Musica(
                    musica['id'],
                    musica['nome'],
                    tempo_formatado,
                    musica['artista'],
                    musica['album'],
                    musica['caminho']
                )
                self.lista.append(nova_musica)
            # um novo objeto será criado e as músicas do BD carregadas nele sempre que uma playlist for escolhida para a reprodução.

        except Exception as e:
            print(f"Erro ao carregar playlist. {e}")


class Player:
    def __init__(self, playlist: list[Musica], mixer: AudioMixer, manager: Manager, connection):

        # recebe uma lista de objetos Musica carregada pela classe Playlist
        self.listaPrincipal = playlist
        # recebe um objeto AudioMixer
        self.mixer = mixer
        self.manager = manager
        self.connection = connection
        # lista de prioridade para enfileirar as próximos músicas a serem tocadas.
        self.listaPrioridade = []

        self.pilha = []  # armazena o histórico de reprodução da playlsit principal
        self.status = "Tocando"
        self.loop = False

    # essa é uma função interna que inicializa/atualiza o buffer.
    def initBuffer(self):
        # buffer a princípio recebe primeiro item da playlist a ser tocada.
        self.buffer = self.listaPrincipal.pop(0)
        print("Buffer carregado.")
        self.mixer.initMixer()
        self.mixer.carregarMixer(self.buffer)
        self.mixer.tocar(0)

    # reinicia música.
    def restart(self):
        self.mixer.restart()

    # ativa e desativa a loop.
    def setLoop(self):
        if self.loop:
            self.mixer.stop()
            self.mixer.tocar(0)
            self.loop = False
        else:
            self.mixer.stop()
            self.mixer.tocar(-1)
            self.loop = True

    # atualiza informações no tertminal.
    def atualizaPlayer(self):
        print(
            f"{self.status}:{self.buffer.nome} - {self.buffer.autor} | {self.buffer.album} | {self.buffer.duracao}")

    # passa para próxima música na fila.
    def proxima(self):
        self.pilha.append(self.buffer)
        # verifica se não há músicas na lista de prioridade.
        if not self.listaPrioridade:

            # verifica se a playlist principal não está vazia
            if self.listaPrincipal:
                self.buffer = self.listaPrincipal.pop(0)
            else:
                print("Não há músicas na playlist principal.")
                return

        else:
            # músicas da fila de prioridade passam a frente.
            self.buffer = self.listaPrioridade[0]
            del self.listaPrioridade[0]

        # com o buffer recarregado, podemos recarregar o mixer.
        self.mixer.stop()
        self.mixer.carregarMixer(self.buffer)
        self.mixer.tocar(0)

        # self.atualizaPlayer()

    # volta para a música anterior.
    def anterior(self):
        if self.pilha:
            self.listaPrincipal.insert(0, self.buffer)
            self.buffer = self.pilha.pop()

            # com o buffer recarregado, podemos recarregar o mixer.
            self.mixer.stop()
            self.mixer.carregarMixer(self.buffer)
            self.mixer.tocar(0)
            # self.atualizaPlayer()
        else:
            print("Nenhuma música no histórido de reprodução.")

    # pausa e despausa.
    def pause(self):
        if self.status == "Tocando":
            self.status = "Parado"
        else:
            self.status = "Tocando"

        self.mixer.pause_unpause()
        # self.atualizaPlayer()

    # adiciona música a fila de prioridade sem interromper a reprodução. - revisar parâmetros desse método.
    def addFila(self):
        nome = str(input("Busca(nome, artista ou album): ")).strip()

        if not nome:
            print("ERRO. O nome foi inserido como campo vazio.")
            return
        try:
            musicas = self.manager.buscar_musica(self.connection, nome)

            for musica in musicas:
                print(
                    f"ID: {musica['id']}, nome: {musica['nome']}, artista: {musica['artista']}")

            id = int(input("Insira o ID da música: "))
            escolha = self.manager.buscar_uma_musica(self.connection, id)

            if not escolha:
                print("Erro ao buscar pela ID.")
                return

            nova_musica = Musica(
                escolha['id'],
                escolha['nome'],
                escolha['duracao'],
                escolha['artista'],
                escolha['album'],
                escolha['caminho']
            )
            self.listaPrioridade.append(nova_musica)
            print(f"Sucesso. '{nova_musica.nome}' adicionada a fila.")
        except Exception as e:
            print(f"Erro inesperado ao adicionar a fila. {e}")

    # encerra reprodução e limpa o mixer.
    def encerraRep(self):
        self.mixer.stop()
        self.mixer.unloadMixer()
        print("Encerrando reprodução.")


# Interface de terminal que se comunica com o banco de dados.
class Controle:
    def __init__(self, manager: Manager, connection, mixer: AudioMixer):
        self.manager = manager
        self.connection = connection
        self.mixer = mixer

    def buscarUmaMusica(self):
        nome = str(input("Busca (nome, artista ou album): "))
        musicas = self.manager.buscar_musica(self.connection, nome)
        for musica in musicas:
            print(
                f"id: {musica['id']}, nome: {musica['nome']}, artista:{musica['artista']}, album: {musica['album']}.")

    # busca uma musica no banco de dados e retorna o id. ->check
    def mostrarMusicas(self):
        self.buscarUmaMusica()

        try:
            id = int(input("Insira o id da musica: "))
            escolha = self.manager.buscar_uma_musica(self.connection, id)
            return escolha['id']
        except ValueError:
            print("ID inválido.")
            return None

    # cria uma playlist no banco de dados. ->check
    def criarPlaylist(self):
        nome = str(input("Insira o nome da nova playlist: ")).strip()
        self.manager.inserir_playlist(self.connection, nome)

    def buscarPlaylists(self):
        nome = str(input("Busca (nome da playlist): "))
        playlists = self.manager.buscar_playlist(self.connection, nome)
        for playlist in playlists:
            print(f"id: {playlist['id']}, nome: {playlist['nome']}")

    # busca uma playlist no banco de dados e retorna o id. ->check
    def buscarUmaPlaylist(self):
        self.buscarPlaylists()
        id = int(input("Insira o id da playlist: "))
        escolha = self.manager.buscar_uma_playlist(self.connection, id)
        return escolha['id']

    def mostrarPlaylists(self):
        playlist_todas = self.manager.listar_playlists(self.connection)

        for playlist in playlist_todas:
            print(f"{playlist['id']}, {playlist['nome']}.")

    # isere uma música em uma playlsit no banco de dados. ->check
    def inserirMusica(self):
        id_playlist = self.buscarUmaPlaylist()
        id_musica = self.mostrarMusicas()

        if id_musica and id_playlist:
            self.manager.inserir_relacionamento(
                self.connection, id_musica, id_playlist)

    # remove música de uma playlist do banco de dados. ->check
    def removerMuisca(self):
        id_playlist = self.buscarUmaPlaylist()
        id_musica = self.mostrarMusicas()
        self.manager.remover_relacionamento(
            self.connection, id_musica, id_playlist)

    # lista todas as músicas em uma playlist ->check
    def verPlaylist(self):
        id_playlist = self.buscarUmaPlaylist()
        musicas = self.manager.listar_musicas_playlist(
            self.connection, id_playlist)

        for musica in musicas:
            print(
                f"{musica['indice']}. nome: {musica['nome']} | {musica['artista']} | {musica['album']} |")

    # Swap de indices dentro da playlist ->check
    def swap_indices(self):
        try:
            # Inputs protegidos pelo try (se digitarem letras, o except captura)
            id_playlist = int(input("ID da playlist a ser editada: "))

            id_musica_A = int(input("ID da musica A: "))
            musica_A = self.manager.buscar_musica_playlist(
                self.connection, id_musica_A, id_playlist)

            # Validação: a música A existe na playlist?
            if not musica_A:
                print(
                    f"Música com ID {id_musica_A} não foi encontrada nesta playlist.")
                return

            id_musica_B = int(input("ID da musica B: "))
            musica_B = self.manager.buscar_musica_playlist(
                self.connection, id_musica_B, id_playlist)

            # Validação: a música B existe na playlist?
            if not musica_B:
                print(
                    f"Música com ID {id_musica_B} não foi encontrada nesta playlist.")
                return

            # Agora sim, pegamos os índices com segurança
            indice_A = musica_A['indice']
            indice_B = musica_B['indice']

            # 1. Move a música A para um índice temporário (-1) para liberar o índice_A
            self.manager.atualiza_relacionamento(
                self.connection, id_musica_A, id_playlist, -1)

            # 2. Agora que o índice_A está livre, move a música B para o lugar de A
            self.manager.atualiza_relacionamento(
                self.connection, id_musica_B, id_playlist, indice_A)

            # 3. Por fim, move a música A (que estava no -1) para o lugar original de B
            self.manager.atualiza_relacionamento(
                self.connection, id_musica_A, id_playlist, indice_B)

            print("Swap de índices realizado com sucesso!")

        except ValueError:
            print("Erro: Por favor, digite apenas números inteiros para os IDs.")
        except Exception as e:
            print(f"Erro ao realizar o swap: {e}")

    def deletarPlaylist(self):
        id_playlist = self.buscarUmaPlaylist()
        self.manager.remove_playlist(self.connection, id_playlist)

    def iniciarPlaylist(self):
        playlist_obj = Playlist(self.manager, self.connection)
        id = self.buscarUmaPlaylist()
        playlist_obj.carregarPlaylist(id)
        return playlist_obj

    def reproducao(self):
        playlist_obj = self.iniciarPlaylist()

        if not playlist_obj.lista:
            print("A playlist selecionada está vazia.")
            return

        player = Player(playlist_obj.lista, self.mixer,
                        self.manager, self.connection)
        player.initBuffer()

        while True:
            if player.mixer.checkMusica() == False and player.status != "Parado":
                if not player.listaPrincipal and not player.listaPrioridade:
                    print("Fim da playlist.")
                    break
                else:
                    player.proxima()
            else:
                print("\n===== PLAYER DE MÚSICA =====")
                print("Execute ações pelo terminal;")
                player.atualizaPlayer()
                print("<-[1 - anterior], [2 - pause/play] ||, [3 - recomecar], [4 - loop], [5 - proxima]->\n"
                      "\n [6]adicionar musica a fila"
                      "\n [0]para parar.")
                try:
                    op = int(input("> "))
                    if op == 0:
                        player.encerraRep()
                        break
                    elif op == 1:
                        player.anterior()
                    elif op == 2:
                        player.pause()
                    elif op == 3:
                        player.restart()
                    elif op == 4:
                        player.setLoop()
                    elif op == 5:
                        player.proxima()
                    elif op == 6:
                        player.addFila()
                    else:
                        print("Opção inválida, tente novamente.")
                except ValueError:
                    print("Digite apenas números válidos.")
                except Exception as e:
                    print(f"Erro. {e}")

    # junção de tudo em uma interface de terminal.
    def menu(self):
        while True:
            print("\n===== MENU INICIAL ======="
                  "\n[1].criar playlist"
                  "\n[2].adicionar musicas a playlist"
                  "\n[3].buscar uma musica"
                  "\n[4].remover musica de uma playlist"
                  "\n[5].visualizar uma playlist"
                  "\n[6].visualizar todas as playlists"
                  "\n[7].organizar playlist "
                  "\n[8].deletar uma playlist"
                  "\n[9].tocar playlist"
                  "\n[0]. sair ")
            try:
                op = int(input("sua escolha: "))
            except ValueError:
                print("Digite apenas números.")
                continue

            # adicionar tratamento de erro para tipo de dados inválido.
            if op == 0:
                break
            elif op == 1:
                self.criarPlaylist()
            elif op == 2:
                self.inserirMusica()
            elif op == 3:
                self.buscarUmaMusica()
            elif op == 4:
                self.removerMuisca()
            elif op == 5:
                self.verPlaylist()
            elif op == 6:
                self.mostrarPlaylists()
            elif op == 7:
                while True:
                    print(
                        "Certifique-se de que sabe as IDs da playlist e das músicas que deseja alterar.\n")
                    ct = str(input("Deseja retornar para conferir?(s/n) > "))
                    if ct.upper().strip() == 'S':
                        break
                    elif ct.upper().strip() == 'N':
                        self.swap_indices()
                        break
                    else:
                        print("Opção inválida.")
            elif op == 8:
                self.deletarPlaylist()
            elif op == 9:
                self.reproducao()
            else:
                print("Opção inválida. Tente novamente.")
