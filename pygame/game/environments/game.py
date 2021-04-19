from .gameEnvironment.gameMap import GameMap
from .gameEnvironment.score import Score
from .gameEnvironment.scoreHistory import ScoreHistory

from .agents.agent import getAgent
from .agents.agent import QAgent

import pygame


class Game:
    def __init__(self,manual,map_field_sort, map_size):
        self.manual = manual
        self.show_policy = True
        self.gameMap = GameMap(map_field_sort,map_size)
        self.agent = getAgent(manual, map_size, self.gameMap.get_reward_vector())
        self.score = Score()
        self.score_history = ScoreHistory()

    def printGame(self,screen):
        if self.show_policy:
            if isinstance(self.agent,QAgent):
                self.gameMap.printGameMapWithPolicy(screen, self.agent.q_values)
            else:
                self.gameMap.printGameMapWithPolicyValue(screen, self.agent.field_dict[self.gameMap.get_reward_vector()])
        else:
            self.gameMap.printGameMap(screen)
        self.agent.printAgent(screen)
        self.score.printScore(screen)
        self.score_history.printScoreHistory(screen)
        self.print_title(screen)


    def moveAgent(self, move):
        self.living_penaly = -0.1
        if self.gameMap.is_move_allowed(self.agent.position,move):
            self.agent.moveAgent(move)
            reward = self.gameMap.take_reward(self.agent.position)
            self.score.add_reward(reward+self.living_penaly)
            if not self.manual:
                history = self.agent.stateHistory[-1]
                history_with_reward = (history[0],history[1], reward)
                self.agent.stateHistory[-1] = history_with_reward 
        else:
            if not self.manual:
                reward = 0
                history = self.agent.stateHistory[-1]
                history_with_reward = (history[0],history[1], reward)
                self.agent.stateHistory[-1] = history_with_reward 
                self.score.add_reward(reward+self.living_penaly)
            
    def isEnd(self):
        if self.agent.position == self.gameMap.get_end_position() or self.agent.move_number > 300:
            # if self.agent.move_number > 300:
            #     self.score.add_reward(-10)

            return True
        else:
            return False 

    def save_score(self):
        score = self.score.score
        self.score_history.add_score(score)

    def print_title(self,screen):
        #title_font = pygame.font.Font("freesansbold.ttf",48)
        #title = title_font.render("GridWorld",True,(50,50,50))
        #screen.blit(title,(860,40))
        pass
    
    def reset_after_round(self):
        self.gameMap.resetMap()
        self.score.reset_score()
        if not self.manual:
            self.agent.reset_agent()
        else:
            self.agent.position = (0,0)
    
    def learn_agent(self):
        self.agent.learn(self.gameMap,self.score_history.score_history[-1])

    def change_visible_mode(self):
        self.show_policy = not self.show_policy
