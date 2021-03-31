import pygame 

class Score():

    def __init__(self):
        self.score = 0
        self.gameId = 0

    def printScore(self,screen):
        score_font = pygame.font.Font("freesansbold.ttf",32)
        score = score_font.render("Score: " + str(self.score),True,(50,50,50))
        screen.blit(score,(810,500))

    def add_reward(self,reward):
        self.score+=reward
