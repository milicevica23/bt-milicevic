from .field.field import Field
from .field.fieldSort import FieldSort
from .field.fieldReward import FieldReward

import numpy as np 
class GameMap:
    def __init__(self):
        np.random.seed(3)
        self.field_dict = {}
        self.x_num_field = 23 
        self.y_num_field = 23
        for x in range(self.x_num_field):
            for y in range(self.y_num_field):
                if y == self.y_num_field-1 and x == x==self.x_num_field-1:
                    self.field_dict[(x,y)] = Field(x,y,FieldSort.END, FieldReward.NONE)
                else:        
                    self.field_dict[(x,y)] = Field(x,y,FieldSort.takeRandomField(), FieldReward.takeRandomField())
        np.random.seed()

    def printGameMap(self,screen):
        for position, field in self.field_dict.items():
            field.printField(screen)

    def is_move_allowed(self,position, move):
        new_position = (position[0] + move.value[0],position[1] + move.value[1])
        if new_position[0]<0 or new_position[0]>self.x_num_field-1 or new_position[1]<0 or new_position[1]>self.y_num_field-1 or self.field_dict[new_position].field_sort == FieldSort.WALL:
            return False
        return True

    def take_reward(self,position):
        field = self.field_dict[position]
        return field.take_reward()

    def get_end_position(self):
        return (self.x_num_field-1,self.y_num_field-1)


