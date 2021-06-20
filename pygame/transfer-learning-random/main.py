import pygame
import optparse
import time

from environments.game import Game
from environments.agents.move import Move
screen = pygame.display.set_mode((1200,760))
clock = pygame.time.Clock()
pygame.init()



def startGame(map_field_sort,map_size,agent_name,transfer_agent):
    game = Game(map_field_sort,map_size, transfer_agent)  
    if transfer_agent:
        #game.agent.load_q_agents()
        #game.agent.policy_q_evaluation(game.gameMap)
        #game.agent.evaluate_GPI(game.gameMap)
        #game.agent.evaluate_GPI1(game.gameMap)
        game.agent.evaluate_GPI_dynamic_adding(game.gameMap)
    else:
        if train_agent == "":
            game.agent.learn_environment(game.gameMap)
            game.agent.policy_v_evaluation(game.gameMap)
            game.agent.policy_q_evaluation(game.gameMap)
        else:
            game.agent.load_q_agent(agent_name,game.gameMap)
            game.agent.policy_v_evaluation(game.gameMap)
            game.agent.policy_q_evaluation(game.gameMap)
    
    game.reset_after_round()
    end_round = 1000000
    round = 1
    FPS = 1
    pause = False
    show_every_step = True
    running = True
    while running:
        screen.fill((0,0,0))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    FPS+=1
                if event.key == pygame.K_DOWN:
                    FPS-=1
                if event.key == pygame.K_m:
                    show_every_step = not show_every_step
                if event.key == pygame.K_h:
                    game.score_history.plot_score()
                if event.key == pygame.K_s:
                    game.agent.save_q_agent(game.gameMap)
                if event.key == pygame.K_j:
                    game.score_history.plot_mean_score()
                if event.key == pygame.K_b:
                    pause = not pause
                if event.key == pygame.K_q:
                    game.agent.is_q_value = not game.agent.is_q_value
                    game.score_history.score_history = []
                    game.score_history.score_history_average = []
                    if game.agent.is_q_value:
                        print("q_agent")
                    else:
                        print("v_agent")

        if not pause:
            if round != end_round:
                move = game.agent.getMove(game.gameMap) 
                game.moveAgent(move)
                if(game.isEnd()):
                    game.save_score()
                    game.reset_after_round()
                    round+=1
                    if not show_every_step:
                        game.printGame(screen)
                        print_settings(screen,round,FPS)
                        pygame.display.update()
            else:
                running = False 
        if show_every_step:
            game.printGame(screen)
            print_settings(screen,round,FPS) 
            pygame.display.update()
            print(FPS)
            clock.tick(FPS)
        
        


def print_settings(screen, round, FPS):
    color = (100,100,100)
    round_font = pygame.font.Font("freesansbold.ttf",32)
    round_title = round_font.render("Round: "+ str(round),True,color)
    screen.blit(round_title,(810,10))
    FPS_font = pygame.font.Font("freesansbold.ttf",15)
    if FPS == 0:
        FPS_title = FPS_font.render("FPS:" + str(FPS) +" -> maximal speed" ,True,color)
    else:  
        FPS_title = FPS_font.render("FPS:" + str(FPS),True,color)
    screen.blit(FPS_title,(10,10))



def get_arguments():
    parser = optparse.OptionParser()
    parser.add_option("-m","--manual", action="store_true", dest="manual", help="if selected, game will be started in manual control")
    parser.add_option("-s","--field_sort", action="store", dest="map_field_sort",default="BAHN", help="RANDOM, BAHN, GRASS, SUMPF, ICE")
    parser.add_option("-t","--train_agent", action="store", dest="train_agent",default="", help=" leave empty to learn new agent or write name of agent to be loaded")
    opts, args = parser.parse_args()
    return opts


if __name__ == '__main__':
    opts = get_arguments()
    map_field_sort = opts.map_field_sort # "GRASS"
    train_agent = opts.train_agent
    manual = opts.manual # False
    transfer_agent = True
    map_size = (5,5)
    startGame(map_field_sort,map_size, train_agent, transfer_agent)
    print(opts)
