from .field.field import Field
from .field.fieldSort import FieldSort
from .field.fieldReward import FieldReward
import json
import numpy as np 
from collections import defaultdict
from environments.agents.move import Move

class GameMap:

    def __init__(self, map_field_sort,map_size):
        np.random.seed(3)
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

    def get_reward_vector(self):
        return tuple([reward_tuple[2] for reward_tuple in self.reward_state])


    def load_map(self, map_field_sort):
        size = "5x5"
        dict_field_rewards = self.load_dict(r"C:\Users\amilicev\Desktop\Bachelor\git\BT_Milicevic\pygame\value-iteration-game\map_data\reward\dict_field_rewards_"+ size + ".json")
        dict_field_sort = self.load_dict(r"C:\Users\amilicev\Desktop\Bachelor\git\BT_Milicevic\pygame\value-iteration-game\map_data\sort\dict_field_sort_"+ size + ".json")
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

    def printGameMapWithPolicyValue(self,screen, values):
        for field_position, value in values.items():
            max_value = float("-inf")
            max_move = Move.DOWN
            for move in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                if self.is_move_allowed(field_position,move):
                    new_position = (field_position[0] + move.value[0],field_position[1] + move.value[1])
                    value = values[new_position]
                    if value > max_value:
                        max_move = move
                        max_value = value


            self.field_dict[field_position].print_field_with_policy(screen,max_move)


    def printGameMapWithPolicyValueQValue(self,screen, values):
        for field_position, q_dict in values.items():
            max_value = float("-inf")
            max_move = Move.DOWN
            for move,value in q_dict.items():
                if value > max_value:
                    max_move = move
                    max_value = value
            self.field_dict[field_position].print_field_with_policy(screen,max_move)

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


def generate_map():
    # rewards_to_save = defaultdict(list)
    # sort_to_save = defaultdict(list)
    # np.random.seed()
    #self.save_rewards(rewards_to_save, "dict_field_rewards.txt")
    #self.save_rewards(sort_to_save,"dict_field_sort.txt")
    pass
