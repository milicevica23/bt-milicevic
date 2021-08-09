import pygame 

class Score():

    def __init__(self):
        self.score = 0

    def printScore(self,screen):
        color = (100,100,100)
        score_font = pygame.font.Font("freesansbold.ttf",32)
        score = score_font.render("Score: " + str(round(self.score,3)),True,color)
        screen.blit(score,(810,50))

    def add_reward(self,reward):
        self.score+=reward

    def reset_score(self):
        self.score = 0 
