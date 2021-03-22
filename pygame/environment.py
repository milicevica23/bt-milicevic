import pygame
import optparse
from enum import Enum
import numpy as np 
np.random.seed(3)

screen = pygame.display.set_mode((1200,800))
playerimg = pygame.image.load("icons/robotics.png")

grassimg = pygame.image.load("icons/grass.png")
wallimg = pygame.image.load("icons/wall.png")


class Move(Enum):
    UP = (0,-1)
    DOWN = (0,1)
    LEFT = (-1,0)
    RIGHT = (1,0)

class FieldSort(Enum):
    GRASS = 0
    WALL = 1

    @classmethod
    def takeRandomField(cls):
        return np.random.choice([FieldSort.GRASS,FieldSort.WALL], p=[0.9, 0.1])

class Field():
    def __init__(self,x,y, field_sort):
        self.field_position = (x,y)
        self.field_sort = field_sort

    def printField(self,screen):
        if self.field_sort == FieldSort.GRASS:
            screen.blit(grassimg,(10 + self.field_position[0]*32,10 + self.field_position[1]*32))
        elif self.field_sort == FieldSort.WALL:
            screen.blit(wallimg,(10 + self.field_position[0]*32,10 + self.field_position[1]*32))

class GameMap:
    def __init__(self):
        self.field_dict = {}
        self.x_num_field = 20 
        self.y_num_field = 23 
        for x in range(self.x_num_field):
            for y in range(self.y_num_field):
                self.field_dict[(x,y)] = Field(x,y,FieldSort.takeRandomField())


    def printGameMap(self,screen):
        for position, field in self.field_dict.items():
            field.printField(screen)

    def is_move_allowed(self,position, move:Move):
        new_position = (position[0] + move.value[0],position[1] + move.value[1])
        if new_position[0]<0 or new_position[0]>self.x_num_field-1 or new_position[1]<0 or new_position[1]>self.y_num_field-1 or self.field_dict[new_position].field_sort == FieldSort.WALL:
            return False
        return True

        





class Agent:
    def __init__(self):
        self.position = (0,0)
        
    def moveAgent(self, move : Move):
        self.position = (self.position[0] + move.value[0],self.position[1] + move.value[1])

    def printAgent(self,screen):
        screen.blit(playerimg,(10 + self.position[0]*32,5 + self.position[1]*32))

class Game:
    def __init__(self):
        self.gameMap = GameMap()
        self.agent = Agent()

    def printGame(self,screen):
        self.gameMap.printGameMap(screen)
        self.agent.printAgent(screen)


    def moveAgent(self, move):
        if self.gameMap.is_move_allowed(self.agent.position,move):
            self.agent.moveAgent(move)




def player(screen,playerX,playerY):
    screen.blit(playerimg,(playerX,playerY))

def startProgram():
    
    pygame.init()
    
    game = Game()
    
    pygame.display.set_caption("first environment")

    running = True
    while running:
        screen.fill((0,0,0))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_DOWN:
                    game.moveAgent(Move.DOWN)
                if event.key == pygame.K_UP:
                    game.moveAgent(Move.UP)
                if event.key == pygame.K_LEFT:
                    game.moveAgent(Move.LEFT)
                if event.key == pygame.K_RIGHT:
                    game.moveAgent(Move.RIGHT)
    

        game.printGame(screen)
        pygame.display.update()


def get_arguments():
    parser = optparse.OptionParser()
    parser.add_option("-m","--manual", action="store_true", dest="manual", help="if selected, game will be started in manual control")
    parser.add_option("-b","--bur", action="store", dest="name", help="write name from burcu")
    opts, args = parser.parse_args()
    return opts


if __name__ == '__main__':
    opts = get_arguments()
    startProgram()
    print(opts)