import pygame
import os
from .fieldSort import FieldSort
from .fieldReward import FieldReward
from environments.agents.move import Move
from config import ICONS_PATH


icons_path = r"{}".format(ICONS_PATH)

wallimg = pygame.image.load(os.path.join(icons_path,"wall.png"))


diamantimg = pygame.image.load(os.path.join(icons_path,"diamant.png"))
fireimg = pygame.image.load(os.path.join(icons_path,"fire.png"))
endcastleimg = pygame.image.load(os.path.join(icons_path,"castle.png"))
grassimg = pygame.image.load(os.path.join(icons_path,"grass.png"))
iceroadimg = pygame.image.load(os.path.join(icons_path,"iceroad1.png"))
sumpfimg = pygame.image.load(os.path.join(icons_path,"swamp.png"))
bahnimg = pygame.image.load(os.path.join(icons_path,"road2.png"))

lefticon = pygame.image.load(os.path.join(icons_path,"left5.png"))
righticon = pygame.image.load(os.path.join(icons_path,"right5.png"))
upicon = pygame.image.load(os.path.join(icons_path,"up5.png"))
downicon = pygame.image.load(os.path.join(icons_path,"down5.png"))


FIELD_X_NORMAL = 251
FIELD_Y_NORMAL = 45

FIELD_X_POLICY = FIELD_X_NORMAL + 170
FIELD_Y_POLICY = 45

class Field():
    def __init__(self,x,y):
        self.is_reward = False
        self.field_position = (x,y)
        self.field_sort = None
        self.field_reward = None

    def printField(self,screen):
        #print field sort
        field_sort_images = {
            FieldSort.GRASS : grassimg,
            FieldSort.WALL: wallimg,
            FieldSort.END: endcastleimg,
            FieldSort.ICE: iceroadimg,
            FieldSort.SUMPF: sumpfimg,
            FieldSort.BAHN: bahnimg
        }
        screen.blit(field_sort_images[self.field_sort],(FIELD_X_NORMAL + self.field_position[1]*32,FIELD_Y_NORMAL + self.field_position[0]*32))
        
        if self.is_reward and self.field_sort != FieldSort.WALL and self.field_reward != FieldReward.WIN:
            field_reward_image = {
                FieldReward.FIRE :  fireimg,
                FieldReward.DIAMANT: diamantimg
            } 
            screen.blit(field_reward_image[self.field_reward],(FIELD_X_NORMAL + self.field_position[1]*32,FIELD_Y_NORMAL + self.field_position[0]*32))

    def print_field_with_policy(self,screen, policy):
        if self.field_sort == FieldSort.WALL or self.field_sort == FieldSort.END:
            field_sort_images = {
                FieldSort.WALL: wallimg,
                FieldSort.END: endcastleimg,
            }
            screen.blit(field_sort_images[self.field_sort],(FIELD_X_POLICY + self.field_position[1]*32,FIELD_Y_POLICY + self.field_position[0]*32))
        else:
            field_policy = {
                Move.UP : upicon,
                Move.DOWN: downicon,
                Move.LEFT: lefticon,
                Move.RIGHT: righticon
            }
            screen.blit(field_policy[policy],(FIELD_X_POLICY + self.field_position[1]*32,FIELD_Y_POLICY + self.field_position[0]*32))

        if self.is_reward and self.field_sort != FieldSort.WALL and self.field_reward != FieldReward.WIN:
            field_reward_image = {
                FieldReward.FIRE :  fireimg,
                FieldReward.DIAMANT: diamantimg
            } 
            screen.blit(field_reward_image[self.field_reward],(FIELD_X_POLICY + self.field_position[1]*32,FIELD_Y_POLICY + self.field_position[0]*32))


    def take_reward(self):
        if not self.is_reward:
            return FieldReward.NONE.value
        if self.field_sort == FieldSort.END:
            return FieldReward.NONE.value + self.field_reward.value
        reward = FieldReward.NONE.value + self.field_reward.value
        self.is_reward = False
        return reward


    def take_reward_while_learning(self):
        if not self.is_reward:
            return FieldReward.NONE.value
        if self.field_sort == FieldSort.END:
            return self.field_reward.value
        reward = self.field_reward.value
        self.is_reward = False
        return reward

    def reset_field(self):
        if self.field_reward != FieldReward.NONE:
            self.is_reward = True



