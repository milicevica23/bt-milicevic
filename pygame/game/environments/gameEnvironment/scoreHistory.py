import matplotlib.pyplot as plt
import numpy as np 
import matplotlib.backends.backend_agg as agg
import pygame

class ScoreHistory:

    def __init__(self):
        self.score_history = [0]
        self.image = self.build_plot(self.score_history)

    def add_score(self,score):
        self.score_history.append(score)
        self.image = self.build_plot(self.score_history)

    def printScoreHistory(self,screen):
        screen.blit(self.image, (780,100))
        max_score_font = pygame.font.Font("freesansbold.ttf",32)
        max_score = max_score_font.render("Max Score: " + str(np.max(np.array(self.score_history))),True,(50,50,50))
        screen.blit(max_score,(960,500))
        

    def build_plot(self,data):
        fig = plt.figure(figsize=[4, 3])
        ax = fig.add_subplot(111)
        canvas = agg.FigureCanvasAgg(fig)
        
        ax.plot(data)
        canvas.draw()
        renderer = canvas.get_renderer()

        raw_data = renderer.tostring_rgb()
        size = canvas.get_width_height()
        print(size)
        return pygame.image.fromstring(raw_data, size, "RGB")
                
