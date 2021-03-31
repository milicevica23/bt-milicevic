import pygame
import os
from .fieldSort import FieldSort
from .fieldReward import FieldReward


icons_path = r"C:/Users/amilicev/Desktop/Bachelor/git/BT_Milicevic/pygame/game/environments/icons"
grassimg = pygame.image.load(os.path.join(icons_path,"grass.png"))
wallimg = pygame.image.load(os.path.join(icons_path,"wall.png"))
iceimg = pygame.image.load(os.path.join(icons_path,"ice.png"))

diamantimg = pygame.image.load(os.path.join(icons_path,"diamant.png"))
fireimg = pygame.image.load(os.path.join(icons_path,"fire.png"))
endcastleimg = pygame.image.load(os.path.join(icons_path,"castle.png"))

class Field():
    def __init__(self,x,y, field_sort, field_reward):
        self.field_position = (x,y)
        self.field_sort = field_sort
        self.field_reward = field_reward

    def printField(self,screen):
        #print field sort
        field_sort_images = {
            FieldSort.GRASS : grassimg,
            FieldSort.WALL: wallimg,
            FieldSort.END: endcastleimg
        }
        screen.blit(field_sort_images[self.field_sort],(10 + self.field_position[0]*32,10 + self.field_position[1]*32))
        
        if self.field_reward != FieldReward.NONE and self.field_sort != FieldSort.WALL:
            field_reward_image = {
                FieldReward.FIRE :  fireimg,
                FieldReward.DIAMANT: diamantimg
            } 
            screen.blit(field_reward_image[self.field_reward],(10 + self.field_position[0]*32,10 + self.field_position[1]*32))

    def take_reward(self):
        if self.field_reward == FieldReward.NONE:
            return FieldReward.NONE.value
        reward = self.field_reward.value
        self.field_reward = FieldReward.NONE
        return reward