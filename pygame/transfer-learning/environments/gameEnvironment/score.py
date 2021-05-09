import pygame 

class Score():

    def __init__(self):
        self.score = 0

    def printScore(self,screen):
        score_font = pygame.font.Font("freesansbold.ttf",32)
        score = score_font.render("Score: " + str(round(self.score,3)),True,(50,50,50))
        screen.blit(score,(750,160))

    def add_reward(self,reward):
        self.score+=reward

    def reset_score(self):
        self.score = 0 
