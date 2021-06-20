from .field.field import Field
from .field.fieldSort import FieldSort
from .field.fieldReward import FieldReward
import json
import numpy as np 
from collections import defaultdict
from environments.agents.move import Move

from config import ICONS_PATH,MAP_FIELD_PATH,MAP_REWARD_PATH,DYNAMIC_PATH,USE_DYNAMIC,USE_HOMOGEN_DYNAMIC
import re
import random 

class GameMap:
    
    def __init__(self, map_field_sort,map_size):
        np.random.seed(4)
        self.field_dict = {}
        self.x_num_field = map_size[0] 
        self.y_num_field = map_size[0]
        for x in range(self.x_num_field):
            for y in range(self.y_num_field):
                if y == self.y_num_field-1 and x == self.x_num_field-1:
                    self.field_dict[(x,y)] = Field(x,y)
                    self.field_dict[(x,y)].is_reward = True
                    self.field_dict[(x,y)].field_sort = FieldSort.END
                    self.field_dict[(x,y)].field_reward = FieldReward.WIN
                else:        
                    self.field_dict[(x,y)] = Field(x,y)
        self.load_map(map_field_sort)

        self.reward_state = []
        for x in range(self.x_num_field):
            for y in range(self.y_num_field):
                if self.field_dict[(x,y)].field_reward != FieldReward.NONE and self.field_dict[(x,y)].field_reward != FieldReward.WIN:
                    self.reward_state.append((x,y,1)) 


        self.field_dynamics = {}
        self.load_dynamics()
        self.HOMOGEN_DYNAMIC = (-1,-1,-1)
        self.TRAINING = True
        self.RANDOM_DYNAMIC = False
        self.current_field_dynamics = {}


    def load_dynamics(self):
        path = DYNAMIC_PATH
        with open(path, 'r') as inputfile:
            string = inputfile.read()
        load_dict = json.loads(json.loads(string))
        dict_to_load = {}
        for field_position_str, dynamics in load_dict.items():
            field_position = from_string_to_tuple(field_position_str)
            dict_to_load[field_position] = tuple(dynamics)

        self.field_dynamics = dict_to_load

    
    def get_field_dynamic(self,field_position):
        if USE_DYNAMIC:
            #if USE_HOMOGEN_DYNAMIC:
            if self.TRAINING:
                if self.RANDOM_DYNAMIC:
                    return self.current_field_dynamics[field_position]
                else:
                    return self.HOMOGEN_DYNAMIC
            else:
                return self.field_dynamics[field_position]
        else:
            return self.field_dict[field_position].field_sort.value

    def get_reward_vector(self):
        return tuple([reward_tuple[2] for reward_tuple in self.reward_state])

    def load_map(self, map_field_sort):
        dict_field_rewards = self.load_dict(r"{}".format(MAP_REWARD_PATH))
        dict_field_sort = self.load_dict(r"{}".format(MAP_FIELD_PATH))
        for sort, array_of_position in dict_field_sort.items():
            for position in array_of_position:
                tuple_position = (position[0],position[1])
                if tuple_position not in self.field_dict or tuple_position[0] == self.x_num_field-1 and tuple_position[1] == self.y_num_field-1:
                    continue
                if sort == "WALL":
                    self.field_dict[tuple_position].field_sort = FieldSort[sort]
                else:
                    if map_field_sort == "RANDOM":
                        self.field_dict[tuple_position].field_sort = FieldSort.takeRandomField()
                    else:
                        self.field_dict[tuple_position].field_sort = FieldSort[map_field_sort]

        for reward, array_of_position in dict_field_rewards.items():
            for position in array_of_position:
                tuple_position = (position[0],position[1])
                if tuple_position not in self.field_dict or tuple_position[0] == self.x_num_field-1 and tuple_position[1] == self.y_num_field-1:
                    continue
                if reward == "NONE":
                    self.field_dict[tuple_position].field_reward = FieldReward[reward]
                else:
                    self.field_dict[tuple_position].is_reward = True
                    self.field_dict[tuple_position].field_reward = FieldReward[reward]
                    

    def load_dict(self,file_name):
        with open(file_name,"r") as json_file:
            data = json.loads(json.load(json_file))
        return data

    def save_dict(self,dict_to_save,file_name):
        with open(file_name, 'w') as outfile:
            json.dump(json.dumps(dict_to_save), outfile)

    def printGameMap(self,screen):
        for position, field in self.field_dict.items():
            field.printField(screen)

    def is_move_allowed(self,position, move):
        new_position = (position[0] + move.value[0],position[1] + move.value[1])
        if new_position[0] < 0 or new_position[0]>self.x_num_field-1 or new_position[1]<0 or new_position[1]>self.y_num_field-1 or self.field_dict[new_position].field_sort == FieldSort.WALL:
            return False
        return True

    def take_reward(self,position):
        for index, state in enumerate(self.reward_state):
            if position[0] == state[0] and position[1] == state[1]:
                self.reward_state[index]= (state[0],state[1],0)

        return self.field_dict[position].take_reward()

    def take_reward_while_learning(self,game_state, position):
        for index,state in enumerate(game_state):
            reward_value_position = (self.reward_state[index][0], self.reward_state[index][1])
            if state == 0:
                self.field_dict[reward_value_position].is_reward = False
            else:
                self.field_dict[reward_value_position].is_reward = True
        return self.field_dict[position].take_reward_while_learning()



    def is_there_reward(self,game_state, position):
        for index,state in enumerate(game_state):
            reward_value_position = (self.reward_state[index][0], self.reward_state[index][1])
            if state == 1:
                if reward_value_position[0] == position[0] and reward_value_position[1] == position[1]:
                    return True
        return False


    def is_there_not_reward(self,game_state, position,test):
        #mora nekako da se uzmu samo stejtovi koji mogu da dodju
        ind = True
        count = 0
        for index,state in enumerate(game_state):
            reward_value_position = (self.reward_state[index][0], self.reward_state[index][1])
            if test[index] != game_state[index]:
                count +=1 
                if reward_value_position[0] == position[0] and reward_value_position[1] == position[1]:
                    if state == 1:
                        ind= False
                else:
                    ind= False
        if count != 1:
            return False
        return ind

    def get_end_position(self):
        return (self.x_num_field-1,self.y_num_field-1)

    def resetMap(self):
        for position in self.field_dict.keys():
            self.field_dict[position].reset_field()
        
        self.reward_state = []
        for x in range(self.x_num_field):
            for y in range(self.y_num_field):
                if self.field_dict[(x,y)].field_reward != FieldReward.NONE and self.field_dict[(x,y)].field_reward != FieldReward.WIN:
                    self.reward_state.append((x,y,1)) 


    def generate_dynamics(self):
        map_size = (5,5)
        #path = "/home/aleks/tmp/dynamics.json"
        min_dynamic = 0.01
        max_dynamic = 0.99
        field_dynamics = {}
        x,y = map_size
        for i in range(0,x):
            for j in range(0,y):
                while True:
                    main_direction = round(random.uniform(min_dynamic, max_dynamic),2)
                    #main_direction = round(min_dynamic + random.random(max_dynamic-min_dynamic),2)
                    if main_direction * 100 % 2 == 0:
                        break
                half = round((1 - main_direction)/2,2)
                field_dynamics[(i,j)] = (main_direction,half,half) 
                
        #dict_to_save = {}
        #for field_position, dynamic in field_dynamics.items():
        #    dict_to_save[str(field_position)] = dynamic

        #with open(path, 'w') as outfile:
        #    json.dump(json.dumps(dict_to_save), outfile)
        #print(field_dynamics)
        self.current_field_dynamics = field_dynamics


def from_string_to_tuple(tuple_string):
    return tuple([int(re.findall(r'\d+', element)[0]) for element in tuple_string.split(",")])