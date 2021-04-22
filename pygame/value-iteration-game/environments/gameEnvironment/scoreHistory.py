import matplotlib.pyplot as plt
import numpy as np 
import matplotlib.backends.backend_agg as agg
import pygame

class ScoreHistory:

    def __init__(self):
        self.score_history = []
        self.score_history_average = []
        #self.image = self.build_plot(self.score_history)

    def add_score(self,score):
        self.score_history.append(score)
        self.score_history_average.append(np.mean(np.array(self.score_history)))
        #self.image = self.build_plot(self.score_history)

    def printScoreHistory(self,screen):
        if len(self.score_history) != 0:  
            max_score_font = pygame.font.Font("freesansbold.ttf",32)
            max_score = max_score_font.render("Max Score: " + str(round(np.max(np.array(self.score_history)),3)),True,(50,50,50))
            screen.blit(max_score,(750,200))

            average_score_font = pygame.font.Font("freesansbold.ttf",32)
            average_score = average_score_font.render("Mean Score: " + str(round(np.mean(np.array(self.score_history)),3)),True,(50,50,50))
            screen.blit(average_score,(750,240))
    
    def plot_score(self):
        plt.plot(self.score_history)
        plt.xlabel("#game")
        plt.ylabel("score")
        plt.show()
        plt.clf()
    
    def plot_mean_score(self):
        plt.plot(self.score_history_average)
        plt.xlabel("#game")
        plt.ylabel("average score")
        plt.show()
        plt.clf()

    def build_plot(self,data):
        fig = plt.figure(1,figsize=[4, 3])
        ax = fig.add_subplot(111)
        canvas = agg.FigureCanvasAgg(fig)
        
        ax.plot(data)
        #canvas.draw()
        #renderer = canvas.get_renderer()

        #raw_data = renderer.tostring_rgb()
        #size = canvas.get_width_height()
        plt.show()
        return pygame.image.fromstring(raw_data, size, "RGB")
                
