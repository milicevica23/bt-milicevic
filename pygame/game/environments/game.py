from .gameEnvironment.gameMap import GameMap
from .gameEnvironment.score import Score
from .gameEnvironment.scoreHistory import ScoreHistory

from .agents.agent import getAgent

import pygame


class Game:
    def __init__(self,manual):
        self.manual=manual
        self.gameMap = GameMap()
        self.agent = getAgent("manual")
        self.score = Score()
        self.score_history = ScoreHistory()

    def printGame(self,screen):
        self.gameMap.printGameMap(screen)
        self.agent.printAgent(screen)
        self.score.printScore(screen)
        self.score_history.printScoreHistory(screen)
        self.print_title(screen)


    def moveAgent(self, move):
        if self.gameMap.is_move_allowed(self.agent.position,move):
            self.agent.moveAgent(move)
            reward = self.gameMap.take_reward(self.agent.position)
            self.score.add_reward(reward)
            history = self.agent.stateHistory[-1]
            history_with_reward = (history[0],history[1], reward)
            self.agent.stateHistory[-1] = history_with_reward 
        else:
            reward = 0
            history = self.agent.stateHistory[-1]
            history_with_reward = (history[0],history[1], reward)
            self.agent.stateHistory[-1] = history_with_reward 
            self.score.add_reward(reward)
            
    def isEnd(self):
        if self.agent.position == self.gameMap.get_end_position() or self.agent.move_number > 5000:
            self.score_history.add_score(self.score.score)
            self.gameMap = GameMap()
            self.score = Score()
            self.agent.position = (0,0)
            self.agent.move_number=0
            return True
        else:
            return False 

    def print_title(self,screen):
        #title_font = pygame.font.Font("freesansbold.ttf",48)
        #title = title_font.render("GridWorld",True,(50,50,50))
        #screen.blit(title,(860,40))
        pass
        


