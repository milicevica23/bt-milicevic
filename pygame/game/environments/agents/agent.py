import pygame
import os
from abc import ABC, abstractmethod
from .move import Move
import numpy as np
import math
icons_path = r"C:/Users/amilicev/Desktop/Bachelor/git/BT_Milicevic/pygame/game/environments/icons"
playerimg = pygame.image.load(os.path.join(icons_path,"robotics.png"))
import logging
import json 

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
        for index,value in enumerate(reversed(self.stateHistory)):
            position,move,action_reward = value
            current_value = self.q_values[position][move]
            #reward = current_value + self.learning_rate * (action_reward + self.gamma * reward - current_value)
            reward = current_value + self.learning_rate * (self.gamma * reward - current_value)
            #reward = current_value + self.learning_rate * (-0.001 + self.gamma * reward - current_value)
            self.q_values[position][move] = reward

    def reset_agent(self):
        self.position = (0,0)
        self.move_number = 0
        self.stateHistory.clear()

def getAgent(manual, map_size, reward_vector):
    if manual:
        return ManualAgent()
    else:  
        return VAgent(map_size,reward_vector)
        #return QAgent(map_size)


class VAgent(Agent,ABC):

    def __init__(self, map_size, reward_vector):
        self.stateHistory = []
        self.position = (0,0)
        self.map_value = dict()
        self.game_field_size = map_size
        self.learning_rate=0.1
        self.gamma=0.9
        self.exploratory_rate = 0.90
        self.manual_exploratory_wert = 0.5
        self.move_number=0
        self.go_random = True
        field_value_init = [[0 for el in range(len(reward_vector))] for it in range(2**len(reward_vector))]
        for i in range(len(reward_vector)):
            flag = False
            count = 0
            step = 2**(len(reward_vector)-i-1)
            for row in range(2**len(reward_vector)):        
                if count % step == 0:
                    flag = not flag
                if flag:
                    field_value_init[row][i] = 1 
                count +=1

        self.field_dict = {}

        for combination in field_value_init:
            position_dict = {}
            for x_index in range(map_size[0]):
                for y_index in range(map_size[1]):
                    position_dict[(x_index,y_index)] = 0
            self.field_dict[tuple(combination)] = position_dict
        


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
        title = title_font.render("Eps:" + str(round(self.exploratory_rate,3)),True,(50,50,50))
        screen.blit(title,(750,40))

    def printQValues(self):
        for x in range(self.game_field_size[0]):
            for y in range(self.game_field_size[1]):
                print(x,y)
                print(self.q_values[(x,y)])
            print("!!!!!!!!!!!!!!!!!!!!!!!!!")

    def getMove(self,round,game_map):
        max_value = float("-inf")
        max_move = Move.DOWN
        if self.go_random:
            EPS_END = 0.01
            EPS_START = 0.9
            EPS_DECAY = 20000
            self.exploratory_rate = EPS_END + (EPS_START - EPS_END) * math.exp(-1. * round / EPS_DECAY)
        else:
            self.exploratory_rate = self.manual_exploratory_wert
        if np.random.uniform(0, 1) <= self.exploratory_rate: #self.go_random:#
            max_move = np.random.choice([Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN])
            while not game_map.is_move_allowed(self.position,max_move):
                max_move = np.random.choice([Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN])
        else:
            for move in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                if game_map.is_move_allowed(self.position,move):
                    new_position = (self.position[0] + move.value[0],self.position[1] + move.value[1]) 
                    value = self.field_dict[game_map.get_reward_vector()][new_position]
                    if value > max_value:
                        max_move = move
                        max_value = value
            
        field_sort_probabilities = game_map.field_dict[self.position].field_sort.value
        max_move = self.chooseRandomMove(max_move,[field_sort_probabilities[0],field_sort_probabilities[1],field_sort_probabilities[2]])

        new_max_position = (self.position[0] + max_move.value[0],self.position[1] + max_move.value[1])
        self.stateHistory.append((game_map.get_reward_vector(),new_max_position))
        return max_move

    def learn(self,game_map,reward):
        for index,value in enumerate(reversed(self.stateHistory)):
            game_reward_vector, position, current_reward = value
            current_value = self.field_dict[game_reward_vector][position]
            #print("delta", reward - current_value)
            reward = current_value + self.learning_rate * (reward - current_value)
            self.field_dict[game_reward_vector][position] = reward

    def reset_agent(self):
        self.position = (0,0)
        self.move_number = 0
        self.stateHistory.clear()
    
    def save_agent(self,file_name):
        path= "pygame/game/agent_data/" + file_name + ".json"
        dict_to_save = {}
        for key, value in self.field_dict.items():
            map_dict_to_save = {}
            for field_point, value1 in value.items():
                map_dict_to_save[str(field_point)] = value1
            dict_to_save[str(key)] = map_dict_to_save
        with open(path, 'w') as outfile:
            json.dump(json.dumps(dict_to_save), outfile)