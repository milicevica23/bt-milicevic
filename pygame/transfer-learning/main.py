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

def startGame(map_field_sort,map_size,train_agent):


    game = Game(False, map_field_sort,map_size)  
    if train_agent == "":
        game.agent.learn_environment(game.gameMap)
    else:
        game.agent.load_agent(train_agent)
    
    game.reset_after_round()
    end_round = 1000000
    round = 1
    FPS = 1
    show_every_step = True
    running = True
    while running:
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
                if event.key == pygame.K_s:
                    agent_name = input("write agent name? ")
                    game.agent.save_agent(agent_name)
                if event.key == pygame.K_j:
                    game.score_history.plot_mean_score()
                if event.key == pygame.K_q:
                    game.is_q_value = not game.is_q_value
                    game.score_history.score_history = []
                    game.score_history.score_history_average = []
                    if game.is_q_value:
                        print("q_agent")
                    else:
                        print("v_agent")

        if round != end_round:
            move = game.agent.getMove(round, game.gameMap,game.is_q_value) 
            game.moveAgent(move)
            if(game.isEnd()):
                game.save_score()
                game.printGame(screen)
                game.reset_after_round()
                round+=1
                print_settings(screen,round,FPS)
                pygame.display.update()
        else:
            running = False 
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



def startProgram(manual,map_field_sort, map_size, train_agent):
    pygame.init()
    if manual:
        startManualGame(map_field_sort,map_size)
    else:
        startGame(map_field_sort,map_size, train_agent)

def get_arguments():
    parser = optparse.OptionParser()
    parser.add_option("-m","--manual", action="store_true", dest="manual", help="if selected, game will be started in manual control")
    parser.add_option("-s","--field_sort", action="store", dest="map_field_sort",default="SUMPF", help="RANDOM, BAHN, GRASS, SUMPF, ICE")
    parser.add_option("-t","--train_agent", action="store", dest="train_agent",default="", help="\"\" to learn new agent or write name of agent to be loaded")
    opts, args = parser.parse_args()
    return opts


if __name__ == '__main__':
    opts = get_arguments()
    map_field_sort = opts.map_field_sort # "GRASS"
    train_agent = opts.train_agent# ""
    manual = opts.manual # False
    map_size = (5,5)
    startProgram(manual,map_field_sort, map_size, train_agent)
    print(opts)
