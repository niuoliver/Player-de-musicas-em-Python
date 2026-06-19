from banco_dados import Manager
from mutagen.mp3 import MP3
from mutagen.easyid3 import EasyID3
from mutagen.mp3 import HeaderNotFoundError
import os


# ferramenta de manipulação de matadados.
# MUDAR MÉTODO DE OBTENÇÃO DO LOCAL DO DIRETÓRIO DE MÚSICAS PARA QUE FUNCIONE DE FORMA GENÉRICA.
class Ferramenta:
    def __init__(self, bd_manager: Manager, connection):
        # pasta músicas deve sempre permanercer inalterada junto à raiz do projeto.
        self.local_muiscas = rf"{os.getcwd()}\musicas"

        self.bd_manager = bd_manager
        self.connection = connection

    # realiza varredura no diretório de músicas. *está funcionando.
    def varrerDiretorio(self):
        diretorio = self.local_muiscas

        # verifica se o diretório é válido.
        if not os.path.isdir(diretorio):
            print(f"O diretório de músicas não encontrado ou inexistente.")
            return

        print(f"Buscnado em: {diretorio}\n")

        arquivos = os.listdir(diretorio)
        encontrou_mp3 = False

        for arquivo in arquivos:
            # filtra por extensões .mp3 dos arquivos.
            if arquivo.lower().endswith('.mp3'):
                encontrou_mp3 = True
                caminho_completo = os.path.join(diretorio, arquivo)

                try:
                    # Utiliza o mutagen para ler o arquivo MP3 e seus metadados (ID3)
                    audio = MP3(caminho_completo, ID3=EasyID3)

                    # Extrai título e artista se existirem, senão define como 'Desconhecido'
                    titulo = audio.get('title', ['Sem título'])[0]
                    artista = audio.get('artist', ['Artista Desconhecido'])[0]
                    duracao_segundos = int(audio.info.length)
                    duracao_formatada = f"{duracao_segundos // 60}:{duracao_segundos % 60:02d}"

                    print(f"Arquivo: {arquivo}")
                    print(f"Título: {titulo}")
                    print(f"Artista: {artista}")
                    print(f"Duração: {duracao_formatada}")
                    print("-" * 40)
                except HeaderNotFoundError:
                    # Caso o arquivo tenha a extensão .mp3 mas esteja corrompido ou não seja um MP3 real
                    print(
                        f"Arquivo: {arquivo} (Erro: Arquivo MP3 inválido ou corrompido)")
                    print("-" * 40)
                except Exception as e:
                    print(f"Arquivo: {arquivo} (Erro ao ler metadados: {e})")
                    print("-" * 40)

            if not encontrou_mp3:
                print("Nenhum arquivo .mp3 encontrado neste diretório.")

    # ferramenta de edição de metadados.
    def editor(self, caminho_arquivo: str, artista, album, titulo):
        try:
            # carrega tags do arquivo.
            try:
                audio = EasyID3(caminho_arquivo)
            # inicializa um novo, caso o arquivo não tenha tags.
            except (HeaderNotFoundError, Exception):
                novas_tags = EasyID3()
                novas_tags.save(caminho_arquivo)
                audio = EasyID3(caminho_arquivo)

            # altera metadados.
            audio["artist"] = artista
            audio["album"] = album
            audio["title"] = titulo

            # salva alterações.
            audio.save()
            print("Metadados alterados.")

            # atualiza banco de dados para manter a sincronização.
            querry_update = """
            UPDATE musica 
            SET nome = ?, artista = ?, album = ? 
            WHERE caminho = ?
            """

            with self.connection:
                self.connection.execute(
                    querry_update, (titulo, artista, album, caminho_arquivo))
                self.connection.commit()

        except Exception as e:
            print(f"Erro ao editar metadados: {e}")

    # interface do usuário no terminal para edição de metadados.
    def editaMetaDados(self):
        diretorio = self.local_muiscas
        '''serializa os arquivos .mp3 em um array de objetos para que possamos editar os metadados um a um.'''
        arquivos = [arquivo for arquivo in os.listdir(
            diretorio) if arquivo.lower().endswith(".mp3")]
        while True:
            for index, arquivo in enumerate(arquivos, start=1):
                print(f"{index} - {arquivo}.")
            # validação de entrada.
            try:
                op = int(input("Escolha o arquivo que deseja editar: "))
                if op < 1 or op > len(arquivos):
                    print("Opção inválida. Escolha um número dentro do limite.")
                    continue

                caminho_arquivo = os.path.abspath(
                    os.path.join(diretorio, arquivos[op-1]))
                print(f"\nEditando: {arquivos[op-1]}")
                titulo = str(input("Novo nome da musica: ")).strip()
                artista = str(input("Novo artista da musica: ")).strip()
                album = str(input("Novo album da musica: ")).strip()

                self.editor(caminho_arquivo,
                            artista, album, titulo)

            except ValueError:
                print("Digite um número válido.")
                continue

            loop_op = int(
                input("Deseja alterar mais arquivos?\n[1].sim\n[2].não\n->"))
            if loop_op == 2:
                break

    # recebe conexão com banco de dados como parâmetro.
    def sincronizaBancoDados(self):
        '''
        Varre o diretório em busca de .mp3. Lê os metadados com Mutagen
        e insere no banco se o caminho ainda não estiver registrado.
        '''
        diretorio = self.local_muiscas

        if not os.path.isdir(diretorio):
            print("Diretório de músicas não encontrado ou inexistente.")
            return

        # inicia a busca por músicas no diretório.
        arquivos = os.listdir(diretorio)

        querry_check = "SELECT 1 FROM musica WHERE caminho = ?"

        for arquivo in arquivos:
            if arquivo.lower().endswith('.mp3'):
                caminho_completo = os.path.abspath(
                    os.path.join(diretorio, arquivo))

                # verifica a existëncia de um banco de dados conectado.
                cursor = self.connection.execute(
                    querry_check, (caminho_completo,))
                existe = cursor.fetchone()

                if existe:
                    # se existir no banco de dados pula para a próxima.
                    continue

                # se não existir, abre o arquivo com mutagen para ler os metadados.
                try:
                    audio = MP3(caminho_completo, ID3=EasyID3)

                    # Extrai os dados se existirem, senão coloca None (o método inserir_musica tratará o nome)
                    nome_meta = audio.get('title', [None])[0]
                    artista_meta = audio.get('artist', [None])[0]
                    album_meta = audio.get('album', [None])[0]
                    duracao_meta = float(
                        audio.info.length) if audio.info else None

                    # chamada da função de inserção no BD.
                    self.bd_manager.inserir_musica(
                        self.connection, nome_meta, artista_meta, album_meta, duracao_meta, caminho_completo)

                except HeaderNotFoundError:
                    print(
                        f" Erro: O arquivo '{arquivo}' está corrompido ou não é um MP3 válido.")
                except Exception as e:
                    print(f"Erro ao ler metadados de '{arquivo}': {e}")
        print("\nSincronização com banco de dados concluida.\n")
