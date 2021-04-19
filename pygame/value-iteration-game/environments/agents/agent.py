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
from ..gameEnvironment.field.fieldSort import FieldSort 
from ..gameEnvironment.field.fieldReward import FieldReward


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
    

def getAgent(manual, map_size, reward_vector):
    if manual:
        return ManualAgent()
    else:  
        return VAgent(map_size,reward_vector)
        #return QAgent(map_size)


class VAgent(Agent,ABC):

    def __init__(self, map_size, reward_vector):
        self.go_random = False
        self.move_number = 0
        self.stateHistory = []
        self.position = (0,0)
        self.game_field_size = map_size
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
        screen.blit(playerimg,(10 + self.position[1]*32,5 + self.position[0]*32))
        # title_font = pygame.font.Font("freesansbold.ttf",32)
        # title = title_font.render("Eps:" + str(round(self.exploratory_rate,3)),True,(50,50,50))
        # screen.blit(title,(750,40))
        

    def getMove(self,round,game_map):
        max_value = float("-inf")
        max_move = Move.DOWN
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

    def learn_environment(self,game_map):
        i=0
        while True:
            delta = 0.0

            for game_state, position_values in self.field_dict.items():
                for field_position, value in position_values.items():
                    #if game_map.field_dict[field_position].field_sort == FieldSort.END or game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                    #    continue
                    if game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                        continue
                    old_value = self.field_dict[game_state][field_position]
                    max_value = float("-inf")
                    for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                        if game_map.is_move_allowed(field_position,action):
                            value_for_action = self.calculate_field_value(action,field_position,game_map,game_state)
                            if value_for_action > max_value:
                                max_value = value_for_action
                    self.field_dict[game_state][field_position] = max_value
                    delta += np.abs(old_value - max_value)
            # if i > 4:
            #     break
            # i+=1
            print(delta)
            if delta < 1e-9:
                break        
     
    def calculate_field_value(self,action,field_position,game_map,game_state):
        field_sort_probabilities = game_map.field_dict[field_position].field_sort.value
        field_probabilities = {}
        
        action_maping = {
            Move.UP : {Move.UP : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.DOWN : {Move.DOWN : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.LEFT : {Move.LEFT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]},
            Move.RIGHT : {Move.RIGHT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]}
        }
        
        value_sum = 0.0
        for direction, probabilities in action_maping[action].items():
            if game_map.is_move_allowed(field_position,direction):
                new_position = (field_position[0] + direction.value[0],field_position[1] + direction.value[1])
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * game_map.take_reward_while_learning(game_state,field_position) + 0
                else:
                    value_sum += probabilities * (game_map.take_reward_while_learning(game_state,field_position) + 0.9 * self.field_dict[game_state][new_position])
        
        return value_sum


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