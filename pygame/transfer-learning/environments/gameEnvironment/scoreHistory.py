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
        color = (100,100,100)
        font = pygame.font.Font("freesansbold.ttf",32)
        position_x = 810
        if len(self.score_history) != 0:      
            max_score = font.render("Max Score: " + str(round(np.max(np.array(self.score_history)),3)),True,color)
            screen.blit(max_score,(position_x,90))

            average_score = font.render("Mean Score: " + str(round(np.mean(np.array(self.score_history)),3)),True,color)
            screen.blit(average_score,(position_x,130))
        else:
            max_score = font.render("Max Score: nan",True,color)
            screen.blit(max_score,(position_x,90))

            average_score = font.render("Mean Score: nan",True,color)
            screen.blit(average_score,(position_x,130))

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
                
