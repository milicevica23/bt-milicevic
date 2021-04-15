import pygame
import os
from abc import ABC, abstractmethod
from .move import Move
import numpy as np
import math
icons_path = r"C:/Users/amilicev/Desktop/Bachelor/git/BT_Milicevic/pygame/game/environments/icons"
playerimg = pygame.image.load(os.path.join(icons_path,"robotics.png"))
import logging

class Agent(ABC):
    def __init__(self):
        self.position = (0,0)
    
    @abstractmethod
    def getMove(self):
        raise NotImplemented 


    @abstractmethod
    def moveAgent(self, move : Move):
        raise NotImplemented
    
    @abstractmethod
    def printAgent(self,screen):
        raise NotImplemented

class ManualAgent(Agent,ABC):
    def __init__(self):
        self.position = (0,0)
        self.move_number = 0
    
    def getMove(self, move, game_map):
        field_sort_probabilities = game_map.field_dict[self.position].field_sort.value
        print(field_sort_probabilities)
        new_move = self.chooseRandomMove(move,[field_sort_probabilities[0],field_sort_probabilities[1],field_sort_probabilities[2]])
        return new_move

    def moveAgent(self, move : Move):
        self.move_number +=1 
        self.position = (self.position[0] + move.value[0],self.position[1] + move.value[1])
    
    def printAgent(self,screen):
        screen.blit(playerimg,(10 + self.position[0]*32,5 + self.position[1]*32))

    def chooseRandomMove(self, action, probabilities = [0.8, 0.1, 0.1]):
        if action == Move.UP:
            return np.random.choice([Move.UP, Move.LEFT, Move.RIGHT], p=probabilities)
        if action == Move.DOWN:
            return np.random.choice([Move.DOWN, Move.LEFT, Move.RIGHT], p=probabilities)
        if action == Move.LEFT:
            return np.random.choice([Move.LEFT, Move.UP, Move.DOWN], p=probabilities)
        if action == Move.RIGHT:
            return np.random.choice([Move.RIGHT,Move.UP, Move.DOWN], p=probabilities)
    

class QAgent(Agent,ABC):

    def __init__(self, game_field_size):
        self.stateHistory = []
        self.position = (0,0)
        self.q_values = dict()
        self.game_field_size = game_field_size
        self.learning_rate=0.9
        self.gamma=0.9
        self.exploratory_rate = 0.95
        self.current_exp_value=0
        self.move_number=0
        for x in range(game_field_size[0]):
            for y in range(game_field_size[1]):
                q_dict = dict()
                q_dict[Move.UP] = 0# np.random.uniform(0, 1)
                q_dict[Move.DOWN] = 0# np.random.uniform(0, 1)
                q_dict[Move.LEFT] = 0# np.random.uniform(0, 1)
                q_dict[Move.RIGHT] = 0# np.random.uniform(0, 1)
                self.q_values[(x,y)] = q_dict


    def chooseRandomMove(self, action, probabilities = [0.8, 0.1, 0.1]):
        if action == Move.UP:
            return np.random.choice([Move.UP, Move.LEFT, Move.RIGHT], p=probabilities)
        if action == Move.DOWN:
            return np.random.choice([Move.DOWN, Move.LEFT, Move.RIGHT], p=probabilities)
        if action == Move.LEFT:
            return np.random.choice([Move.LEFT, Move.UP, Move.DOWN], p=probabilities)
        if action == Move.RIGHT:
            return np.random.choice([Move.RIGHT,Move.UP, Move.DOWN], p=probabilities)


    def moveAgent(self, move : Move):
        self.move_number+=1
        self.position = (self.position[0] + move.value[0],self.position[1] + move.value[1])
    
    def printAgent(self,screen):
        screen.blit(playerimg,(10 + self.position[0]*32,5 + self.position[1]*32))
        title_font = pygame.font.Font("freesansbold.ttf",32)
        title = title_font.render("Eps:" + str(round(self.current_exp_value,3)),True,(50,50,50))
        screen.blit(title,(750,40))

    def printQValues(self):
        for x in range(self.game_field_size[0]):
            for y in range(self.game_field_size[1]):
                print(x,y)
                print(self.q_values[(x,y)])
            print("!!!!!!!!!!!!!!!!!!!!!!!!!")

    def getMove(self,round,game_map):
        max_q_value = float("-inf")
        max_q_move = Move.DOWN
        EPS_END = 0.00001
        EPS_START = 0.9
        EPS_DECAY = 200
        eps_threshold = EPS_END + (EPS_START - EPS_END) * math.exp(-1. * round / EPS_DECAY)
        self.current_exp_value = eps_threshold
        # self.current_exp_value=((1-self.exploratory_rate) + (self.exploratory_rate/round))
        # if np.random.uniform(0, 1) <= ((1-self.exploratory_rate) + (self.exploratory_rate/round)):
        #     max_q_move = np.random.choice([Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN])
        if np.random.uniform(0, 1) <= eps_threshold:
             max_q_move = np.random.choice([Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN])
        else:
            q_dict = self.q_values[self.position]
            for move,q_value in q_dict.items():
                if q_dict[move] > max_q_value:
                    max_q_move = move
                    max_q_value = q_dict[move]
            
            field_sort_probabilities = game_map.field_dict[self.position].field_sort.value
            max_q_move = self.chooseRandomMove(max_q_move,[field_sort_probabilities[0],field_sort_probabilities[1],field_sort_probabilities[2]])

        self.stateHistory.append((self.position, max_q_move))
        return max_q_move

    def learn(self,game_map,reward):
        #print("LEARNING")
        #print(len(self.q_values))
        #because of end state
        for index,value in enumerate(reversed(self.stateHistory)):
            position,move,action_reward = value
            current_value = self.q_values[position][move]
            #reward = current_value + self.learning_rate * (action_reward + self.gamma * reward - current_value)
            reward = current_value + self.learning_rate * (self.gamma * reward - current_value)
            #reward = current_value + self.learning_rate * (-0.001 + self.gamma * reward - current_value)
            self.q_values[position][move] = reward
            #print(self.q_values[position][move])
        #self.printQValues()

    def reset_agent(self):
        self.position = (0,0)
        self.move_number = 0
        self.stateHistory.clear()

def getAgent(manual):
    if manual:
        return ManualAgent()
    else:  
        return QAgent((23,23))