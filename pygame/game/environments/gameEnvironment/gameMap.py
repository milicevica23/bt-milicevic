from .field.field import Field
from .field.fieldSort import FieldSort
from .field.fieldReward import FieldReward
import json
import numpy as np 
from collections import defaultdict
from environments.agents.move import Move

class GameMap:

    def __init__(self):
        np.random.seed(3)
        self.field_dict = {}
        self.x_num_field = 23 
        self.y_num_field = 23
        for x in range(self.x_num_field):
            for y in range(self.y_num_field):
                if y == self.y_num_field-1 and x == x==self.x_num_field-1:
                    self.field_dict[(x,y)] = Field(x,y)
                    self.field_dict[(x,y)].field_sort = FieldSort.END
                    self.field_dict[(x,y)].field_reward = FieldReward.WIN
                else:        
                    self.field_dict[(x,y)] = Field(x,y)
        self.load_map("GRASS")


    def load_map(self, map_field_sort):
        dict_field_rewards = self.load_dict(r"C:\Users\amilicev\Desktop\Bachelor\git\BT_Milicevic\pygame\game\dict_field_rewards.json")
        dict_field_sort = self.load_dict(r"C:\Users\amilicev\Desktop\Bachelor\git\BT_Milicevic\pygame\game\dict_field_sort.json")
        #print(type(dict_field_rewards))
        #print(type(dict_field_rewards))
        #print(dict_field_sort)
        for sort, array_of_position in dict_field_sort.items():
            for position in array_of_position:
                tuple_position = (position[0],position[1])
                if sort == "WALL":
                    self.field_dict[tuple_position].field_sort = FieldSort[sort]
                else:
                    if map_field_sort == "RANDOM":
                        self.field_dict[tuple_position].field_sort = FieldSort.takeRandomField()
                    else:
                        self.field_dict[tuple_position].field_sort = FieldSort["GRASS"]

        for reward, array_of_position in dict_field_rewards.items():
            for position in array_of_position:
                tuple_position = (position[0],position[1])
                if reward == "NONE":
                    self.field_dict[tuple_position].field_reward = FieldReward[reward]
                else:
                    self.field_dict[tuple_position].is_reward = True
                    self.field_dict[tuple_position].field_reward = FieldReward[reward]
                    

    def load_dict(self,file_name):
        with open(file_name,"r") as json_file:
            data = json.loads(json.load(json_file))
        return data

    def save_dict(self,dict_to_save,file_name ):
        with open(file_name, 'w') as outfile:
            json.dump(json.dumps(dict_to_save), outfile)

    def printGameMap(self,screen):
        for position, field in self.field_dict.items():
            field.printField(screen)

    def printGameMapWithPolicy(self,screen, q_values):
        for position, field in self.field_dict.items():
            position_q_dictionary = q_values[position]
            max_value = float("-inf")
            max_move = Move.UP
            for move, q_value in position_q_dictionary.items():
                if q_value > max_value:
                    max_move = move
                    max_value = q_value


            field.print_field_with_policy(screen,max_move)

    def is_move_allowed(self,position, move):
        new_position = (position[0] + move.value[0],position[1] + move.value[1])
        if new_position[0]<0 or new_position[0]>self.x_num_field-1 or new_position[1]<0 or new_position[1]>self.y_num_field-1 or self.field_dict[new_position].field_sort == FieldSort.WALL:
            return False
        return True

    def take_reward(self,position):
        return self.field_dict[position].take_reward()

    def get_end_position(self):
        return (self.x_num_field-1,self.y_num_field-1)

    def resetMap(self):
        for position in self.field_dict.keys():
            self.field_dict[position].reset_field()


def generate_map():
    # rewards_to_save = defaultdict(list)
    # sort_to_save = defaultdict(list)
    # np.random.seed()
    #self.save_rewards(rewards_to_save, "dict_field_rewards.txt")
    #self.save_rewards(sort_to_save,"dict_field_sort.txt")
    pass
