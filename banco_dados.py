from typing import Optional
from pathlib import Path
import sqlite3


# classe criada para centralizar todas as operções com banco de dados.
class Manager():
    def __init__(self, nome: str):
        self.nome = nome

    # conecta com o banco de dados. Se não houver um banco de dados com aquele nome, cria um.
    def conectar_bd(self):
        try:
            connection = sqlite3.connect(self.nome)
            # permite acessar colunas pelo nome.
            connection.row_factory = sqlite3.Row
            # ativa integridade referencial
            connection.execute("PRAGMA foreign_keys = ON")
            return connection
        except Exception as e:
            print(f"Erro: {e}")
            raise

    # construção das tabelas do banco de dados.
    def criar_tabelas(self, connection):
        querry = """
        CREATE TABLE IF NOT EXISTS musica (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            artista TEXT,
            album TEXT,
            duracao REAL, 
            caminho TEXT NOT NULL UNIQUE
        );
        """
        try:
            with connection:
                connection.execute(querry)
            print("\nTabela musica criada.\n")
        except Exception as e:
            print(f"\n{e}. Erro na tabela musica\n")

        querry = """
        CREATE TABLE IF NOT EXISTS playlist (
            id   INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT    NOT NULL UNIQUE
        );
        """
        try:
            with connection:
                connection.execute(querry)
            print("\nTabela playlist criada.\n")
        except Exception as e:
            print(f"\n{e}. Erro na tabela playlist\n")

        querry = """
        CREATE TABLE IF NOT EXISTS Musica_Playlist (
            id_musica   INTEGER NOT NULL REFERENCES Musica(id)   ON DELETE CASCADE,
            id_playlist INTEGER NOT NULL REFERENCES Playlist(id) ON DELETE CASCADE,
            indice      INTEGER NOT NULL,
            PRIMARY KEY (id_musica, id_playlist),
            UNIQUE (id_playlist, indice)   -- indice unico dentro de cada playlist
        );
        """
        try:
            with connection:
                connection.execute(querry)
            print("\nTabela Musica_Playlist criada.\n")
        except Exception as e:
            print(f"\n{e}. Erro na tabela Musica_Playlist\n")

        try:
            with connection:
                connection.commit()
            print("\nAlterações salvas\n.")
        except Exception as e:
            print(f"\n{e}. Não foi possível salvar alterações.\n")

# -------CRUD-MÚSICAS------------------------------
    # inserção de músicas no banco de dados.
    def inserir_musica(self, connection, nome: Optional[str] = None, artista: Optional[str] = None, album: Optional[str] = None, duracao: Optional[float] = None, caminho: Optional[str] = None):
        # Se a música não tiver um nome descrito nos metadados, o nome do arquivo vai para o bd.
        if nome == None:
            nome = Path(caminho).stem
        querry = """
        INSERT INTO musica (nome, artista, album, duracao, caminho)
        VALUES (?, ?, ?, ?, ?)
        """
        try:
            with connection:
                connection.execute(
                    querry, (nome, artista, album, duracao, caminho,))
                connection.commit()
            print("Musica adcionada.")
        except Exception as e:
            print(f"{e}. Não foi possível adcionar música.")
    # definir um meio de realizar uma varredura no diretório de músicas procurando por arquivos que ainda não estão salvos no banco de dados.

    # listar todas as músicas ordenadas por nome e artista.
    def listar_musicas(self, connection) -> list[sqlite3.Row]:
        querry = """SELECT * 
        FROM musica 
        ORDER BY artista, nome"""

        return connection.execute(querry).fetchall()

    # buscar músicas pelo noem, artista ou album.
    def buscar_musica(self, connection, termo: str) -> list[sqlite3.Row]:
        like = f"%{termo}%"
        querry = """SELECT * FROM musica
        WHERE nome LIKE ? OR
              artista LIKE ? OR
              album LIKE ?
        ORDER BY artista, nome"""

        return connection.execute(querry, (like, like, like,)).fetchall()

    # buscar uma múscica pelo id
    def buscar_uma_musica(self, connection, id_musica: int) -> list[sqlite3.Row]:
        querry = """SELECT * FROM musica WHERE id = ?"""

        return connection.execute(querry, (id_musica,)).fetchone()

    # remoção de músicas. Possíveis relacionamentos com Playlsit são removidos com CASCADE.
    def remove_musica(self, connection, id: int):
        querry = """DELETE FROM musica WHERE id = ?"""

        try:
            with connection:
                connection.execute(querry, (id,))
                connection.commit()
                print(f"musica de id {id} removida.")
        except Exception as e:
            print(f"{e}. Erro ao remover música do banco de dados.")

# -------CRUD-PLAYLISTS------------------------------
     # inserção de playlists no banco de dados.
    def inserir_playlist(self, connection, nome):
        querry = """
        INSERT INTO playlist (nome)
        VALUES (?)
        """
        try:
            with connection:
                connection.execute(querry, (nome,))
                connection.commit()
            print("playlist adcionada.")
        except Exception as e:
            print(f"{e}. Não foi possível adcionar playlist.")

    # listar todas as playlists.
    def listar_playlists(self, connection) -> list[sqlite3.Row]:
        querry = """SELECT * 
        FROM playlist 
        ORDER BY nome"""

        return connection.execute(querry).fetchall()

    # buscar playlists pelo nome.
    def buscar_playlist(self, connection, termo: str) -> list[sqlite3.Row]:
        like = f"%{termo}%"

        querry = """
        SELECT * 
        FROM playlist 
        WHERE nome LIKE ? 
        ORDER BY nome """

        return connection.execute(querry, (like,)).fetchall()

    # buscar uma playlist pelo id.
    def buscar_uma_playlist(self, connection, id_playlist) -> list[sqlite3.Row]:
        querry = """SELECT * FROM playlist WHERE id = ?"""

        return connection.execute(querry, (id_playlist,)).fetchone()

    # remover uma playlist. As entradas em Musica_Playlist são removidas via CASCADE.
    def remove_playlist(self, connection, id: int):
        querry = """DELETE FROM playlist WHERE id = ?"""

        try:
            with connection:
                connection.execute(querry, (id,))
                connection.commit()
            print(f"playlist de id {id} deletada.")
        except Exception as e:
            print(f"{e}. Erro ao deletar playlist.")

# -------CRUD-RELACIONAMENTOS------------------------------
    # adiciona relacionamento de música e playlsit calculando o indicie dinamicamente.
    def inserir_relacionamento(self, connection, id_musica: int, id_playlist: int):
        querry = """
        INSERT OR IGNORE INTO Musica_Playlist (id_musica, id_playlist, indice)
        VALUES(?, ?, 
            (SELECT COALESCE(MAX(indice), 0) + 1 
                FROM Musica_Playlist 
                WHERE id_playlist = ?)
        )
        """
        try:
            with connection:
                connection.execute(
                    querry, (id_musica, id_playlist, id_playlist,))
                connection.commit()
            print("música adicionada na playlsit.")
        except Exception as e:
            print(f"{e}. Erro ao inserir música em playlist.")

    # remoção de relacionamento.
    def remover_relacionamento(self, connection, id_musica: int, id_playlist: int):
        querry = """DELETE FROM Musica_Playlist 
        WHERE id_musica LIKE ? 
        AND id_playlist LIKE ?"""

        try:
            with connection:
                connection.execute(querry, (id_musica, id_playlist,))
                connection.commit()
            print("musica removida da playlist.")
        except Exception as e:
            print(f"{e}. Erro na remoção da musica.")

    # listar músicas por playlist.
    def listar_musicas_playlist(self, connection, id_playlist: int) -> list[sqlite3.Row]:
        querry = """SELECT m.*, mp.indice
        FROM musica m
        JOIN Musica_Playlist mp 
        ON mp.id_musica = m.id
        WHERE mp.id_playlist = ?
        ORDER BY mp.indice
        """

        return connection.execute(querry, (id_playlist,)).fetchall()

    # busca uma música dentro da playlist.
    def buscar_musica_playlist(self, connection, id_musica: int, id_playlist: int) -> sqlite3.Row:
        # Ajustados os erros de digitação: m.id, mp.id_musica e .fetchone()
        querry = """
        SELECT m.*, mp.indice
        FROM musica m
        JOIN Musica_Playlist mp ON mp.id_musica = m.id
        WHERE mp.id_musica = ? AND mp.id_playlist = ?
        """

        # Usamos fetchone() em vez de fetchall() porque a busca é por IDs únicos (retorna apenas 1 linha)
        return connection.execute(querry, (id_musica, id_playlist)).fetchone()

    # atualiza posições de músicas na playlist
    def atualiza_relacionamento(self, connection, id_musica: int, id_playlist: int, indice: int):
        querry = """
        UPDATE Musica_Playlist
        SET indice = ?
        WHERE id_musica = ? AND id_playlist = ?
        """

        try:
            with connection:
                connection.execute(querry, (indice, id_musica, id_playlist,))
                connection.commit()
            print("Atualização feita.")
        except Exception as e:
            print(f"{e}. Erro ao tentat alterar indices.")
