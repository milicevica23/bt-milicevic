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
import re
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

class TransferAgent(Agent,ABC):
    def __init__(self):
      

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
        self.q_field_dict = {}
        for combination in field_value_init:
            v_position_dict = {}
            q_position_dict = {}
            for x_index in range(map_size[0]):
                for y_index in range(map_size[1]):
                    v_position_dict[(x_index,y_index)] = 0
                    q_dict = {}
                    q_dict[Move.UP] = 0# np.random.uniform(0, 1)
                    q_dict[Move.DOWN] = 0# np.random.uniform(0, 1)
                    q_dict[Move.LEFT] = 0# np.random.uniform(0, 1)
                    q_dict[Move.RIGHT] = 0# np.random.uniform(0, 1)
                    q_position_dict[(x_index,y_index)] = q_dict
         
            self.field_dict[tuple(combination)] = v_position_dict
            self.q_field_dict[tuple(combination)] = q_position_dict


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
        
    def getMove(self,round,game_map,is_q_value):
        if is_q_value:
            return self.getQMove(round,game_map)
        else:
            return self.getVMove(round,game_map)



    def getVMove(self,round,game_map):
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

    def getQMove(self,round,game_map):
        max_value = float("-inf")
        max_move = Move.DOWN
        for move,value in self.q_field_dict[game_map.get_reward_vector()][self.position].items():
            if value > max_value:
                max_move = move
                max_value = value
            
        field_sort_probabilities = game_map.field_dict[self.position].field_sort.value
        max_move = self.chooseRandomMove(max_move,[field_sort_probabilities[0],field_sort_probabilities[1],field_sort_probabilities[2]])

        new_max_position = (self.position[0] + max_move.value[0],self.position[1] + max_move.value[1])
        self.stateHistory.append((game_map.get_reward_vector(),new_max_position))
        return max_move

    def learn_environment(self,game_map):
        while True:
            delta = 0.0

            for game_state, position_values in self.field_dict.items():
                for field_position, value in position_values.items():
                    if game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                        continue
                    old_value = self.field_dict[game_state][field_position]
                    max_value = float("-inf")
                    for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                        value_for_action = self.calculate_field_value(action,field_position,game_map,game_state)
                        if value_for_action > max_value:
                            max_value = value_for_action
                    self.field_dict[game_state][field_position] = max_value
                    delta += np.abs(old_value - max_value)
            
            print(delta)
            if delta < 1e-3:
                break 


        for game_state, position_values in self.q_field_dict.items():
            for field_position, q_dict in position_values.items():
                for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                    if game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                        continue
                    q_dict[action] = self.calculate_q_field_value(action, field_position,game_map,game_state)
            
               
     
    def calculate_field_value(self,action,field_position,game_map,game_state):
        field_sort_probabilities = game_map.field_dict[field_position].field_sort.value
        field_probabilities = {}
        
        action_maping = {
            Move.UP : {Move.UP : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.DOWN : {Move.DOWN : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.LEFT : {Move.LEFT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]},
            Move.RIGHT : {Move.RIGHT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]}
        }

        
        if game_map.field_dict[field_position].field_sort == FieldSort.END:
            return game_map.take_reward_while_learning(game_state,field_position)

        if game_map.is_there_reward(game_state,field_position):
            max_value = float("-inf")
            reward = 0
            for cur_game_state, position_values in self.field_dict.items():
                if game_map.is_there_not_reward(cur_game_state,field_position,game_state):
                    value = position_values[field_position]
                    if value > max_value:
                        max_value = value
                        reward = game_map.take_reward_while_learning(game_state,field_position)
            return max_value + reward
        
        value_sum = 0.0
        for direction, probabilities in action_maping[action].items():
            if game_map.is_move_allowed(field_position,direction):
                new_position = (field_position[0] + direction.value[0],field_position[1] + direction.value[1])
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * FieldReward.NONE.value
                else:
                    value_sum += probabilities * (FieldReward.NONE.value + 0.97 * self.field_dict[game_state][new_position])
            else:
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * FieldReward.NONE.value
                else:
                    value_sum += probabilities * (FieldReward.NONE.value + 0.97 * self.field_dict[game_state][field_position])
        return value_sum
        
    def calculate_q_field_value(self,action,field_position,game_map,game_state):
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
                    value_sum += probabilities * game_map.take_reward_while_learning(game_state,field_position)
                else:
                    value_sum += probabilities * (FieldReward.NONE.value + 0.97 * self.field_dict[game_state][new_position])
            else:
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * FieldReward.NONE.value
                else:
                    value_sum += probabilities * (FieldReward.NONE.value + 0.97 * self.field_dict[game_state][field_position]) 
        return value_sum

    def reset_agent(self):
        self.position = (0,0)
        self.move_number = 0
        self.stateHistory.clear()
    
    def save_agent(self,agent_name):
        path= os.path.join(BASE_PATH,EXPERIMENT_PATH,"agent_data" , agent_name + ".json") #-> debuger path
        #path= "agent_data/" + agent_name + ".json"
        dict_to_save = {}
        for key, value in self.field_dict.items():
            map_dict_to_save = {}
            for field_point, field_value in value.items():
                map_dict_to_save[str(field_point)] = field_value
            dict_to_save[str(key)] = map_dict_to_save
        with open(path, 'w') as outfile:
            json.dump(json.dumps(dict_to_save), outfile)

    def load_agent(self,agent_name):
        #path = r"C:\Users\amilicev\Desktop\Bachelor\git\BT_Milicevic\pygame\value-iteration-game\agent_data" + "/"+ agent_name + ".json"
        path = "agent_data/" + agent_name + ".json"
        with open(path, 'r') as inputfile:
            string = inputfile.read()
        map_dict = {}
        load_dict = json.loads(json.loads(string))
        for game_state_string, postion_value in load_dict.items():
            game_state = from_string_to_tuple(game_state_string)
            position_dict = {}
            print(game_state)
            for field_position_string, field_value in postion_value.items():
                position_dict[from_string_to_tuple(field_position_string)] = field_value
            map_dict[game_state] = position_dict
        self.field_dict =  map_dict

def from_string_to_tuple(tuple_string):
    return tuple([int(re.findall(r'\d+', element)[0]) for element in tuple_string.split(",")])