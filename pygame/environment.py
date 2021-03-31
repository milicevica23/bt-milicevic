import pygame
import optparse
from enum import Enum
import numpy as np 
import matplotlib.pyplot as plt
import matplotlib.backends.backend_agg as agg

screen = pygame.display.set_mode((1200,800))
playerimg = pygame.image.load("icons/robotics.png")

grassimg = pygame.image.load("icons/grass.png")
wallimg = pygame.image.load("icons/wall.png")
iceimg = pygame.image.load("icons/ice.png")


diamantimg = pygame.image.load("icons/diamant.png")
fireimg = pygame.image.load("icons/fire.png")

endcastleimg = pygame.image.load("icons/castle.png")


class Move(Enum):
    UP = (0,-1)
    DOWN = (0,1)
    LEFT = (-1,0)
    RIGHT = (1,0)

class FieldSort(Enum):
    GRASS = 0
    WALL = 1
    END = 100

    @classmethod
    def takeRandomField(cls):
        return np.random.choice([FieldSort.GRASS,FieldSort.WALL], p=[0.9, 0.1])

class FieldReward(Enum):
    DIAMANT = 1
    FIRE = -1
    NONE = 0
    WIN = 20

    @classmethod
    def takeRandomField(cls):
        return np.random.choice([FieldReward.DIAMANT,FieldReward.FIRE,FieldReward.NONE], p=[0.1,0.1,0.8])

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
            return 0
        reward = self.field_reward.value
        self.field_reward = FieldReward.NONE
        return reward
        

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


    def printGameMap(self,screen):
        for position, field in self.field_dict.items():
            field.printField(screen)

    def is_move_allowed(self,position, move:Move):
        new_position = (position[0] + move.value[0],position[1] + move.value[1])
        if new_position[0]<0 or new_position[0]>self.x_num_field-1 or new_position[1]<0 or new_position[1]>self.y_num_field-1 or self.field_dict[new_position].field_sort == FieldSort.WALL:
            return False
        return True

    def take_reward(self,position):
        field = self.field_dict[position]
        return field.take_reward()

    def get_end_position(self):
        return (self.x_num_field-1,self.y_num_field-1)



class Agent:
    def __init__(self):
        self.position = (0,0)
            
    def moveAgent(self, move : Move):
        self.position = (self.position[0] + move.value[0],self.position[1] + move.value[1])

    def printAgent(self,screen):
        screen.blit(playerimg,(10 + self.position[0]*32,5 + self.position[1]*32))


class Score():

    def __init__(self):
        self.score = 0
        self.gameId = 0

    def printScore(self,screen):
        score_font = pygame.font.Font("freesansbold.ttf",32)
        score = score_font.render("Score: " + str(self.score),True,(50,50,50))
        screen.blit(score,(810,500))

    def add_reward(self,reward):
        self.score+=reward

class Game:
    def __init__(self):
        self.gameMap = GameMap()
        self.agent = Agent()
        self.score = Score()
        self.score_history = ScoreHistory()

    def printGame(self,screen):
        self.gameMap.printGameMap(screen)
        self.agent.printAgent(screen)
        self.score.printScore(screen)
        self.score_history.printScoreHistory(screen)
        self.print_title(screen)


    def moveAgent(self, move):
        if self.gameMap.is_move_allowed(self.agent.position,move):
            self.agent.moveAgent(move)
            reward = self.gameMap.take_reward(self.agent.position)
            self.score.add_reward(reward)

    def isEnd(self):
        if self.agent.position == self.gameMap.get_end_position():
            self.score_history.add_score(self.score.score)
            self.gameMap = GameMap()
            self.score = Score()
            self.agent.position = (0,0)
            return True
        else:
            return False 

    def print_title(self,screen):
        title_font = pygame.font.Font("freesansbold.ttf",48)
        title = title_font.render("GridWorld",True,(50,50,50))
        screen.blit(title,(860,40))

class ScoreHistory:

    def __init__(self):
        self.score_history = [0]
        self.image = self.build_plot(self.score_history)

    def add_score(self,score):
        self.score_history.append(score)
        self.image = self.build_plot(self.score_history)

    def printScoreHistory(self,screen):
        screen.blit(self.image, (780,100))
        max_score_font = pygame.font.Font("freesansbold.ttf",32)
        max_score = max_score_font.render("Max Score: " + str(np.max(np.array(self.score_history))),True,(50,50,50))
        screen.blit(max_score,(960,500))
        

    def build_plot(self,data):
        fig = plt.figure(figsize=[4, 3])
        ax = fig.add_subplot(111)
        canvas = agg.FigureCanvasAgg(fig)
        
        ax.plot(data)
        canvas.draw()
        renderer = canvas.get_renderer()

        raw_data = renderer.tostring_rgb()
        size = canvas.get_width_height()
        print(size)
        return pygame.image.fromstring(raw_data, size, "RGB")
                



def player(screen,playerX,playerY):
    screen.blit(playerimg,(playerX,playerY))

def startProgram():
    
    pygame.init()
    

    game = Game()
    
    pygame.display.set_caption("first environment")
    manual = true
    if manual:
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

            game.isEnd()
            game.printGame(screen)
            pygame.display.update()
    else:
        running = True
        while running:
            screen.fill((0,0,0))
            move 

            game.isEnd()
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