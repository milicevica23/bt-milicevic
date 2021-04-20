import pygame
import optparse
import time

from environments.game import Game
from environments.agents.move import Move
screen = pygame.display.set_mode((1200,760))
clock = pygame.time.Clock()




def startManualGame(map_field_sort,map_size):
    game = Game(True,map_field_sort,map_size)   
    running = True
    while running:
        screen.fill((0,0,0))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_DOWN:
                    move = game.agent.getMove(Move.DOWN,game.gameMap)
                    game.moveAgent(move)
                if event.key == pygame.K_UP:
                    move = game.agent.getMove(Move.UP,game.gameMap)
                    game.moveAgent(move)
                if event.key == pygame.K_LEFT:
                    move = game.agent.getMove(Move.LEFT,game.gameMap)
                    game.moveAgent(move)
                if event.key == pygame.K_RIGHT:
                    move = game.agent.getMove(Move.RIGHT,game.gameMap)
                    game.moveAgent(move)
                

        if(game.isEnd()):
            game.save_score()
            game.reset_after_round()
        game.printGame(screen)
        pygame.display.update()

def startGame(map_field_sort,map_size):


    game = Game(False, map_field_sort,map_size)  

    game.agent.learn_environment(game.gameMap)
    game.reset_after_round()
    end_round = 1000000
    round = 1
    FPS = 1
    show_every_step = True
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
                if event.key == pygame.K_t:
                    game.agent.go_random = not game.agent.go_random
                    print(game.agent.go_random)
                if event.key == pygame.K_6:
                    game.agent.manual_exploratory_wert += 0.1
                if event.key == pygame.K_5:
                    game.agent.manual_exploratory_wert -= 0.1
                if event.key == pygame.K_s:
                    agent_name = input("write agent name? ")
                    game.agent.save_agent(agent_name)
                if event.key == pygame.K_s:
                    game.gameMap.living_penaly += 0.1
                    print("Living penalty: ", game.gameMap.living_penaly)
                if event.key == pygame.K_s:
                    game.gameMap.living_penaly -= 0.1
                    print("Living penalty: ", game.gameMap.living_penaly)
                    

        if round != end_round:
            move = game.agent.getMove(round, game.gameMap) 
            game.moveAgent(move)
            if(game.isEnd()):
                game.save_score()
                #game.learn_agent()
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



def startProgram(manual,map_field_sort, map_size):
    pygame.init()
    if manual:
        startManualGame(map_field_sort,map_size)
    else:
        startGame(map_field_sort,map_size)

def get_arguments():
    parser = optparse.OptionParser()
    parser.add_option("-m","--manual", action="store_true", dest="manual", help="if selected, game will be started in manual control")
    parser.add_option("-s","--field_sort", action="store", dest="map_field_sort", help="RANDOM, BAHN, GRASS, SUMPF, ICE")
    opts, args = parser.parse_args()
    return opts


if __name__ == '__main__':
    opts = get_arguments()
    map_field_sort = "BAHN"
    manual = False
    map_size = (5,5)
    startProgram(manual,map_field_sort, map_size)
    print(opts)
