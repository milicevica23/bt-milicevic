from .gameEnvironment.gameMap import GameMap
from .gameEnvironment.score import Score
from .gameEnvironment.scoreHistory import ScoreHistory

from .agents.agent import TransferAgent

import pygame


class Game:
    def __init__(self,map_field_sort, map_size):
        self.gameMap = GameMap(map_field_sort,map_size)
        self.agent = TransferAgent(map_size,self.gameMap.get_reward_vector()) #getAgent(map_size, self.gameMap.get_reward_vector(), transfer_agent)
        self.score = Score()
        self.score_history = ScoreHistory()

    def printGame(self,screen):
        self.gameMap.printGameMap(screen)
        self.agent.printAgent(screen)
        self.agent.print_policy(screen,self.gameMap)
        self.agent.print_policy_table(screen,self.gameMap)
        self.agent.print_state(screen,self.gameMap)
        self.agent.print_optimal_score(screen)
        self.score.printScore(screen)
        self.score_history.printScoreHistory(screen)
        self.print_title(screen)
        self.print_environments_grid(screen)


    def moveAgent(self, move):
        if self.gameMap.is_move_allowed(self.agent.position,move):
            self.agent.moveAgent(move)
            reward = self.gameMap.take_reward(self.agent.position)
            self.score.add_reward(reward)
        else:
            reward = self.gameMap.take_reward(self.agent.position)
            self.score.add_reward(reward)  

    def isEnd(self):
        if self.agent.position == self.gameMap.get_end_position() or self.agent.move_number > 300:
            return True
        else:
            return False 

    def save_score(self):
        score = self.score.score
        self.score_history.add_score(score)

    def print_title(self,screen):
        pass
    
    def reset_after_round(self):
        self.gameMap.resetMap()
        self.score.reset_score()
        self.agent.reset_agent()
    
    def learn_agent(self):
        self.agent.learn(self.gameMap,self.score_history.score_history[-1])

    def change_visible_mode(self):
        self.show_policy = not self.show_policy

    
    def print_environments_grid(self, screen):
        border_line_dict = {
            "line1" : [(20,250), (1180,250)],
            "line2" : [(800,260), (800,750)],
            "line3" : [(800,10), (800,240)]
        }

        for line, start_end in border_line_dict.items():
            pygame.draw.line(screen,color=(100,100,100),start_pos=start_end[0], end_pos=start_end[1],width=3)
