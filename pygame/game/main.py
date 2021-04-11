import pygame
import optparse
import time

from environments.game import Game
from environments.agents.move import Move
screen = pygame.display.set_mode((1200,760))
clock = pygame.time.Clock()

def startProgram(manual):
    pygame.init()
    pygame.display.set_caption("first environment")
    if manual:
        startManualGame()
    else:
        startGame()


def startManualGame():
    game = Game(True)   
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

        if(game.isEnd()):
            game.save_score()
            game.reset_after_round()
        game.printGame(screen)
        pygame.display.update()

def startGame():


    game = Game(False)  
    end_round = 10000
    round = 1
    
    FPS = 1
    show_every_step = False
    running = True
    while running:
        
        #if round  6:
            #time.sleep(0.3)
        screen.fill((0,0,0))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    game.change_visible_mode()
                if event.key == pygame.K_UP:
                    FPS+=1
                if event.key == pygame.K_DOWN:
                    FPS-=1
                if event.key == pygame.K_m:
                    show_every_step = not show_every_step
                if event.key == pygame.K_h:
                    game.score_history.plot_score()

        if round != end_round:
            move = game.agent.getMove(round) 
            game.moveAgent(move)
            if(game.isEnd()):
                game.save_score()
                game.learn_agent()
                game.printGame(screen)
                game.reset_after_round()
                round+=1
                print_settings(screen,round,FPS)
                pygame.display.update()
                
                #running = False
        else:
            running = False 
        #game.printGame(screen)
        #pygame.display.update()
        if show_every_step:
            game.printGame(screen)
            print_settings(screen,round, FPS) 
            pygame.display.update()
            print(FPS)
            clock.tick(FPS)
        


def print_settings(screen, round, FPS):
    round_font = pygame.font.Font("freesansbold.ttf",32)
    round_title = round_font.render("Round:"+ str(round),True,(50,50,50))
    screen.blit(round_title,(750,120))

    FPS_font = pygame.font.Font("freesansbold.ttf",32)
    if FPS == 0:
        FPS_title = FPS_font.render("FPS:" + str(FPS) +" -> maximal speed" ,True,(50,50,50))
    else:  
        FPS_title = FPS_font.render("FPS:" + str(FPS),True,(50,50,50))
    screen.blit(FPS_title,(750,80))

def get_arguments():
    parser = optparse.OptionParser()
    parser.add_option("-m","--manual", action="store_true", dest="manual", help="if selected, game will be started in manual control")
    parser.add_option("-b","--bur", action="store", dest="name", help="write name from burcu")
    opts, args = parser.parse_args()
    return opts

from environments.gameEnvironment.gameMap import GameMap
from environments.gameEnvironment.field.fieldReward import FieldReward
if __name__ == '__main__':
    opts = get_arguments()
    startProgram(opts.manual)
    # gamemap = GameMap()
    # running = True
    # while running:
        
    #     #if round  6:
    #         #time.sleep(0.3)
    #     screen.fill((0,0,0))
    #     for event in pygame.event.get():
    #         if event.type == pygame.QUIT:
    #             running = False
    #     gamemap.printGameMap(screen)
    #     pygame.display.update()
    print(opts)
