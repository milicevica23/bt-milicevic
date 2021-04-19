import matplotlib.pyplot as plt
import numpy as np 
import matplotlib.backends.backend_agg as agg
import pygame

class ScoreHistory:

    def __init__(self):
        self.score_history = [0]
        #self.image = self.build_plot(self.score_history)

    def add_score(self,score):
        self.score_history.append(score) 
        #self.image = self.build_plot(self.score_history)

    def printScoreHistory(self,screen):
        # if len(self.score_history)%1000 == 0:
        #     #ax,fig = plt.figure(figsize=[4, 3])
        #     plt.plot(self.score_history)
            
        #     plt.show()
        #     plt.clf()
        #     #plt.close(fig)
        # # screen.blit(self.image, (780,100))
        max_score_font = pygame.font.Font("freesansbold.ttf",32)
        max_score = max_score_font.render("Max Score: " + str(np.max(np.array(self.score_history))),True,(50,50,50))
        screen.blit(max_score,(750,200))
    
    def plot_score(self):
        plt.plot(self.score_history)
        plt.xlabel("#game")
        plt.ylabel("score")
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
                
