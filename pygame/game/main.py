import pygame
import optparse
import time

from environments.game import Game
from environments.agents.move import Move
screen = pygame.display.set_mode((1200,800))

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

        game.isEnd()
        game.printGame(screen)
        pygame.display.update()

def startGame():
    game = Game(False)  
    end_round = 10006
    round = 0 
    running = True
    while running:
        
        #if round  6:
            #time.sleep(0.3)
        screen.fill((0,0,0))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        if round != end_round:
            move = game.agent.getMove(round+1) 
            game.moveAgent(move)
            is_end = game.isEnd()
            if(is_end):
                game.agent.learn(game.gameMap,game.score_history.score_history[-1])
                round+=1
                game.printGame(screen)
                pygame.display.update()
                #running = False
        else:
            running = False 
        #game.printGame(screen)
        #pygame.display.update()
        if round > 30:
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
    startProgram(opts.manual)
    print(opts)