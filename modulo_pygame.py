import pygame
import os
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "hide"
# TESTE DE IMPLEMENTAÇÃO DO PYGAME.

'''
Submodulo 'mixer' do pygame tem funcionalidade de multithreading embutido
asim fica mais fácil.
'''


class AudioMixer:
    def __init__(self):
        self.init = False
        self.pausado = False
        self.carregado = False

    # função chamada ao iniciar a reprodução.
    def initMixer(self):
        try:
            pygame.mixer.init()
            self.init = True
            print("Mixer inicializado.")
        except pygame.error as e:
            print(f"Erro ao inicializar mixer de audio. {e}")
            return

    # função chamada para carregar dados no buffer no mixer.
    def carregarMixer(self, musica_obj):
        if not os.path.exists(musica_obj.caminho):
            print("Caminho do arquivo não encontrado.")
        else:
            try:
                pygame.mixer.music.load(musica_obj.caminho)
                self.carregado = True
                print("Mixer Carregado.")
            except pygame.error as e:
                print(f"Erro ao carregar mixer. {e}")

    # função chamada para iniciar reprodução da música carregada.
    # será chamada em contexstos diferentes com número de repetições diferentes.
    def tocar(self, repeticoes):
        pygame.mixer.music.set_volume(1)
        pygame.mixer.music.play(loops=repeticoes)

    # lógida de pause/unpause
    def pause_unpause(self):
        if self.pausado:
            pygame.mixer.music.unpause()
            self.pausado = False
        else:
            pygame.mixer.music.pause()
            self.pausado = True

    # função chamada para reiniciar a máusica.
    def restart(self):
        if self.pausado:
            pygame.mixer.music.rewind()
            pygame.mixer.music.unpause()
            self.pausado = False
        else:
            pygame.mixer.music.rewind()

    # função chamada para paralizar a reprodução.
    def stop(self):
        pygame.mixer.music.stop()
        print("Reprodução parada.")

    # função chamada para liberar os recursos do mixer.
    def unloadMixer(self):
        pygame.mixer.music.unload()
        print("Mixer Descarregado.")

    def checkMusica(self):
        return pygame.mixer.music.get_busy()
