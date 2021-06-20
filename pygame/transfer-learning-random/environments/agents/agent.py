import pygame
import os
from abc import ABC, abstractmethod
from .move import Move
import numpy as np
import math
from config import ICONS_PATH,AGENT_PATH,AGENT_Q_VALUES,EXPERIMENT_RESULT_PATH
import logging
import json 
from ..gameEnvironment.field.fieldSort import FieldSort 
from ..gameEnvironment.field.fieldReward import FieldReward
import re
import json
import copy
import time
import itertools as comb
from datetime import datetime
import random

icons_path = r"{}".format(ICONS_PATH)

playerimg = pygame.image.load(os.path.join(ICONS_PATH,"robotics.png"))

endcastleimg = pygame.image.load(os.path.join(icons_path,"castle.png"))
grassimg = pygame.image.load(os.path.join(icons_path,"grass.png"))
iceroadimg = pygame.image.load(os.path.join(icons_path,"iceroad1.png"))
sumpfimg = pygame.image.load(os.path.join(icons_path,"swamp.png"))
bahnimg = pygame.image.load(os.path.join(icons_path,"road2.png"))

lefticon = pygame.image.load(os.path.join(icons_path,"left5.png"))
righticon = pygame.image.load(os.path.join(icons_path,"right5.png"))
upicon = pygame.image.load(os.path.join(icons_path,"up5.png"))
downicon = pygame.image.load(os.path.join(icons_path,"down5.png"))

AGENT_X = 251
AGENT_Y = 45

ITERATION = 500


class TransferAgent():
    def __init__(self,map_size,reward_vector):
        self.is_q_value = True
        self.gamma = 0.9999
        self.move_number = 0
        self.position = (0,0)
        self.game_field_size = map_size
        self.q_values = {}
        self.q_values_meta = {}

        self.q_evaluate = {}
        self.evaluation_score = {}


        self.is_q_value = True
        self.gamma = 0.9999
        self.move_number = 0
        self.position = (0,0)
        self.game_field_size = map_size
        field_value_init = [[0 for el in range(len(reward_vector))] for it in range(2**len(reward_vector))]
        for i in range(len(reward_vector)):
            flag = False
            count = 0
            step = 2**(len(reward_vector)-i-1)
            for row in range(2**len(reward_vector)):        
                if count % step == 0:
                    flag = not flag
                if flag:
                    field_value_init[row][i] = 1 
                count +=1

        self.field_dict = {}
        self.q_field_dict = {}
        for combination in field_value_init:
            v_position_dict = {}
            q_position_dict = {}
            for x_index in range(map_size[0]):
                for y_index in range(map_size[1]):
                    v_position_dict[(x_index,y_index)] = 0
                    q_dict = {}
                    q_dict[Move.UP] = 0
                    q_dict[Move.DOWN] = 0
                    q_dict[Move.LEFT] = 0
                    q_dict[Move.RIGHT] = 0
                    q_position_dict[(x_index,y_index)] = q_dict
            
            self.field_dict[tuple(combination)] = v_position_dict
            self.q_field_dict[tuple(combination)] = q_position_dict
        self.value_function_evaluate = copy.deepcopy(self.field_dict)
        #self.q_function_evaluate = copy.deepcopy(self.q_field_dict)
        self.q_function_evaluate = copy.deepcopy(self.field_dict)
        self.q_function_to_environment = copy.deepcopy(self.q_field_dict)

        self.q_evaluate = copy.deepcopy(self.field_dict)

    def chooseRandomMove(self, action, probabilities = [0.8, 0.1, 0.1]):
        if action == Move.UP:
            return np.random.choice([Move.UP, Move.LEFT, Move.RIGHT], p=probabilities)
        if action == Move.DOWN:
            return np.random.choice([Move.DOWN, Move.LEFT, Move.RIGHT], p=probabilities)
        if action == Move.LEFT:
            return np.random.choice([Move.LEFT, Move.UP, Move.DOWN], p=probabilities)
        if action == Move.RIGHT:
            return np.random.choice([Move.RIGHT,Move.UP, Move.DOWN], p=probabilities)
    
    def moveAgent(self, move : Move):
        self.position = (self.position[0] + move.value[0],self.position[1] + move.value[1])


    def getMove_Q_MAX(self,game_map):
        self.move_number+=1

        if game_map.field_dict[self.position].field_sort.name in self.q_values:
            q_value = self.q_values[game_map.field_dict[self.position].field_sort.name]
            max_value = float("-inf")
            max_move = Move.DOWN
            for move,value in q_value[game_map.get_reward_vector()][self.position].items():
                if value > max_value:
                    max_move = move
                    max_value = value
            
            field_sort_probabilities = game_map.get_field_dynamic(self.position)
            max_move = self.chooseRandomMove(max_move,[field_sort_probabilities[0],field_sort_probabilities[1],field_sort_probabilities[2]])
            return max_move
        else:
            for agent_name, q_value in self.q_values.items():
                max_value = float("-inf")
                max_move = Move.DOWN
                for move,value in q_value[game_map.get_reward_vector()][self.position].items():
                    if value > max_value:
                        max_move = move
                        max_value = value

            field_sort_probabilities = game_map.get_field_dynamic(self.position)
            max_move = self.chooseRandomMove(max_move,[field_sort_probabilities[0],field_sort_probabilities[1],field_sort_probabilities[2]])
            return max_move


    def getMove(self,game_map):
        curent_dinamic = game_map.get_field_dynamic(self.position)
        best_dinamic = ""
        min_difference = float("inf")
        for env_dinamic, name in self.q_values_meta.items():
            difference = self.calculate_cullbac_leibler(curent_dinamic,env_dinamic)
            if min_difference > np.abs(difference):
                min_difference = np.abs(difference)
                best_dinamic = name
        q_value = self.q_values[best_dinamic]
        max_value = float("-inf")
        max_move = Move.DOWN
        for move,value in q_value[game_map.get_reward_vector()][self.position].items():
            if value > max_value:
                max_move = move
                max_value = value
        
        field_sort_probabilities = game_map.get_field_dynamic(self.position)
        max_move = self.chooseRandomMove(max_move,[field_sort_probabilities[0],field_sort_probabilities[1],field_sort_probabilities[2]])
        return max_move

    
    def calculate_cullbac_leibler(self,p,q):
        value_sum = 0
        for i in range(len(p)):
            value_sum += p[i] * np.log(p[i]/q[i])
        return value_sum

    def evaluate_agents(self,game_map):
        evaluation_results = {}
        self.transfer_agents = {}
        
        min_dynamic = 0.01
        max_dynamic = 0.99
        number_of_agents = 0
        combinations = []
        for j in range(2,100,2):
            main_direction = j/100
            half = round((1 - main_direction)/2,2)
            new_dynamic = (main_direction,half,half)
            combinations.append(new_dynamic)

        random.shuffle(combinations)
        for new_dynamic in combinations:
            number_of_agents +=1
            game_map.resetMap()
            # while True:
            #     while True:
            #         main_direction = round(random.uniform(min_dynamic, max_dynamic),2)
            #         if main_direction * 100 % 2 == 0:
            #             break
            #     half = round((1 - main_direction)/2,2)
            #     new_dynamic = (main_direction,half,half)
            #     if new_dynamic not in list(self.transfer_agents.keys()):
            #         break

            game_map.TRAINING = True
            game_map.HOMOGEN_DYNAMIC = new_dynamic

            self.learn_environment(game_map)

            self.transfer_agents[new_dynamic] = copy.deepcopy(self.q_field_dict)
            
            game_map.TRAINING = False
            i = 0
            while True:
                delta = 0.0
                for game_state, position_values in self.q_evaluate.items():
                    for field_position, _ in position_values.items():
                        #if game_state == (1,0,0,1,0):
                        #    print("")
                        if game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                            continue
                        old_value = self.q_evaluate[game_state][field_position] 

                        curent_dinamic = game_map.get_field_dynamic(field_position)
                        best_dinamic = (-1,-1,-1)
                        min_difference = float("inf")
                        for env_dinamic in self.transfer_agents.keys():
                            difference = self.calculate_cullbac_leibler(curent_dinamic,env_dinamic)
                            if min_difference > np.abs(difference):
                                min_difference = np.abs(difference)
                                best_dinamic = env_dinamic
                                

                        q_value = self.transfer_agents[best_dinamic]
                        max_value = float("-inf")
                        max_action = Move.DOWN
                        for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                            value_for_action = q_value[game_state][field_position][action]
                            if value_for_action > max_value:
                                max_value = value_for_action
                                max_action = action

                        new_value = self.calculate_q_evaluation_value(max_action,field_position,game_map,game_state)
                        self.q_evaluate[game_state][field_position] = new_value
                        delta += np.abs(old_value - new_value)
                
                print("delta: ", delta)
                print("round", i)
                i +=1
                if delta < 1e-3 or i>1000:
                    break

            
            best_score = self.q_evaluate[(1,1,1,1,1)][(0,0)]
            to_save = {}
            to_save["Q_SCORE"] = best_score
            to_save["AGENTS"] = str(list(self.transfer_agents.keys()))
            evaluation_results[number_of_agents] = to_save


        self.evaluation_score = evaluation_results

        game_map.TRAINING = False

        self.learn_environment(game_map)
        best_score = self.field_dict[(1,1,1,1,1)][(0,0)]
        to_save = {}
        to_save["Q_SCORE"] = best_score
        to_save["AGENTS"] = ["Optimal"]
        number_of_agents+=1
        evaluation_results[number_of_agents] = to_save

        self.save_result(evaluation_results)

    
    def evaluate_agents_with_adding_new(self,game_map):
        evaluation_results = {}
        self.transfer_agents = {}
        
        min_dynamic = 0.01
        max_dynamic = 0.99
        number_of_agents = 0
        combinations = []
        for j in range(2,100,2):
            main_direction = j/100
            half = round((1 - main_direction)/2,2)
            new_dynamic = (main_direction,half,half)
            combinations.append(new_dynamic)

        random.shuffle(combinations)
        for new_dynamic in combinations:
            number_of_agents +=1
            game_map.resetMap()
            # while True:
            #     while True:
            #         main_direction = round(random.uniform(min_dynamic, max_dynamic),2)
            #         if main_direction * 100 % 2 == 0:
            #             break
            #     half = round((1 - main_direction)/2,2)
            #     new_dynamic = (main_direction,half,half)
            #     if new_dynamic not in list(self.transfer_agents.keys()):
            #         break

            game_map.TRAINING = True
            game_map.HOMOGEN_DYNAMIC = new_dynamic

            self.learn_environment(game_map)

            self.transfer_agents[new_dynamic] = copy.deepcopy(self.q_field_dict)
            
            game_map.TRAINING = False
            i = 0
            while True:
                delta = 0.0
                for game_state, position_values in self.q_evaluate.items():
                    for field_position, _ in position_values.items():
                        #if game_state == (1,0,0,1,0):
                        #    print("")
                        if game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                            continue
                        old_value = self.q_evaluate[game_state][field_position] 

                        curent_dinamic = game_map.get_field_dynamic(field_position)
                        best_dinamic = (-1,-1,-1)
                        min_difference = float("inf")
                        for env_dinamic in self.transfer_agents.keys():
                            difference = self.calculate_cullbac_leibler(curent_dinamic,env_dinamic)
                            if min_difference > np.abs(difference):
                                min_difference = np.abs(difference)
                                best_dinamic = env_dinamic
                                

                        q_value = self.transfer_agents[best_dinamic]
                        max_value = float("-inf")
                        max_action = Move.DOWN
                        for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                            value_for_action = q_value[game_state][field_position][action]
                            if value_for_action > max_value:
                                max_value = value_for_action
                                max_action = action

                        new_value = self.calculate_q_evaluation_value(max_action,field_position,game_map,game_state)
                        self.q_evaluate[game_state][field_position] = new_value
                        delta += np.abs(old_value - new_value)
                
                print("delta: ", delta)
                print("round", i)
                i +=1
                if delta < 1e-3 or i>1000:
                    break

            
            best_score = self.q_evaluate[(1,1,1,1,1)][(0,0)]
            to_save = {}
            to_save["Q_SCORE"] = best_score
            to_save["AGENTS"] = str(list(self.transfer_agents.keys()))
            evaluation_results[number_of_agents] = to_save


        self.evaluation_score = evaluation_results

        game_map.TRAINING = False

        self.learn_environment(game_map)
        best_score = self.field_dict[(1,1,1,1,1)][(0,0)]
        to_save = {}
        to_save["Q_SCORE"] = best_score
        to_save["AGENTS"] = ["Optimal"]
        number_of_agents+=1
        evaluation_results[number_of_agents] = to_save

        self.save_result(evaluation_results)


    def evaluate_GPI_dynamic_adding(self, game_map):
        
        AGENTS = []
        total_evaluation = {}
        self.transfer_agents = {}
        self.current_transfer_agents = {}
        for agent_number in range(100):
            print("AGENT NUMBER", agent_number)
            # min_dynamic = 0.01
            # max_dynamic = 1
            # while True:
            #     while True:
            #         main_direction = round(random.uniform(min_dynamic, max_dynamic),2)
            #         if main_direction * 100 % 2 == 0:
            #             break
            #     half = round((1 - main_direction)/2,2)
            #     new_dynamic = (main_direction,half,half)
            #     if main_direction not in AGENTS:
            #         break 
            AGENTS.append(agent_number)

            game_map.TRAINING = True
            game_map.RANDOM_DYNAMIC = True
            game_map.generate_dynamics()
            self.learn_environment(game_map)
            self.transfer_agents[agent_number] = copy.deepcopy(self.q_field_dict)

            
            game_map.TRAINING = False
            self.q_field_dict = copy.deepcopy(self.transfer_agents[agent_number])
            self.policy_q_evaluation_to_environment(game_map)
            self.current_transfer_agents[agent_number] = copy.deepcopy(self.q_function_to_environment)

            game_map.TRAINING = False
            j = 0
            while True:
                delta = 0.0
                for game_state, position_values in self.q_evaluate.items():
                    for field_position, _ in position_values.items():
                        if game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                            continue
                        old_value = self.q_evaluate[game_state][field_position] 
                        
                        best_agent_value = float("-inf")
                        best_agent_name = ""
                        best_agent_move = Move.DOWN
                        for agent in AGENTS:
                            q_value_current = self.current_transfer_agents[agent]
                            max_value = float("-inf")
                            max_action = Move.DOWN
                            for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                                value_for_action = q_value_current[game_state][field_position][action]
                                if value_for_action > max_value:
                                    max_value = value_for_action
                                    max_action = action
                            
                            if max_value > best_agent_value:
                                best_agent_value = max_value
                                best_agent_name = agent
                                best_agent_move = max_action
                        
                        
                        q_value = self.transfer_agents[best_agent_name]
                        total_max_value = float("-inf")
                        total_max_action = Move.DOWN
                        for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                            value_for_action = q_value[game_state][field_position][action]
                            if value_for_action > total_max_value:
                                total_max_value = value_for_action
                                total_max_action = action

                        new_value = self.calculate_q_evaluation_value(total_max_action,field_position,game_map,game_state)
                        self.q_evaluate[game_state][field_position] = new_value
                        delta += np.abs(old_value - new_value)
                
                print("delta: ", delta)
                print("round", j)
                j +=1
                if delta < 1e-3 or j>ITERATION:##TO CHANGE
                    break

            result = {}
            agent_q_values = {}
            for agent, q_values in self.current_transfer_agents.items():
                agent_q_values[agent] = np.max(list(q_values[(1,1,1,1,1)][(0,0)].values()))

            result["AGENT_Q_VALUES"] = agent_q_values
            result["COMBINATION"] = str(list(self.transfer_agents.keys()))
            result["NUMBER_OF_AGENTS"] = str(len(list(self.transfer_agents.keys())))
            result["Q_VALUE"] = self.q_evaluate[(1,1,1,1,1)][(0,0)]
            total_evaluation[agent_number] = result


        game_map.TRAINING = False

        self.learn_environment(game_map)
        best_score = self.field_dict[(1,1,1,1,1)][(0,0)]
        to_save = {}
        to_save["AGENT_Q_VALUES"] = {"Optimal" : "Optimal"}
        to_save["Q_VALUE"] = best_score
        to_save["COMBINATION"] = ["Optimal"]
        to_save["NUMBER_OF_AGENTS"] = str(len(list(self.transfer_agents.keys())))
        total_evaluation[len(AGENTS) +1] = to_save

        self.save_result(total_evaluation)




    def evaluate_GPI(self, game_map):
        ### train agents
        #AGENTS = [0.4,0.6,0.8,0.9]
        AGENTS = [0.6,0.8]
        self.transfer_agents = {}
        for main_direction in AGENTS:
            half = round((1 - main_direction)/2,2)
            new_dynamic = (main_direction,half,half)
            game_map.resetMap()

            game_map.TRAINING = True
            game_map.HOMOGEN_DYNAMIC = new_dynamic

            self.learn_environment(game_map)

            self.transfer_agents[main_direction] = copy.deepcopy(self.q_field_dict)

        ### evaluate combinations of agents
        
        combination_result = {}
        value_in_dictionary = 0
        posible_combination = []
        agent_list = list(self.transfer_agents.keys())
        for number_of_agents in range(1,len(agent_list)+1):
            for combination in list(comb.combinations(agent_list, number_of_agents)):
                posible_combination.append(combination)
        
        posible_combination.append([-1])

        for combination in posible_combination:
            list_of_included_agents = list(combination)
            # min_dynamic = 0.01
            # max_dynamic = 1
            min_dynamic = 0.2
            max_dynamic = 1
            evaluation_results = {}
            self.current_transfer_agents = {}
            for direction in np.arange(min_dynamic,max_dynamic, 0.02):
                
                main_direction = round(direction,2)
                print("COMBINATION", list_of_included_agents, " main direction", direction)
                half = round((1 - main_direction)/2,2)
                map_dynamic = (main_direction,half,half)

                if -1 in combination:
                    game_map.HOMOGEN_DYNAMIC = map_dynamic
                    game_map.TRAINING = True
                    self.learn_environment(game_map)
                    one_map_dynamic_result = {}
                    agent_q_values = {}
                    for agent, q_values in self.current_transfer_agents.items():
                        agent_q_values[agent] = np.max(list(q_values[(1,1,1,1,1)][(0,0)].values()))

                    one_map_dynamic_result["AGENT_Q_VALUES"] = agent_q_values
                    one_map_dynamic_result["COMBINATION"] = str(list_of_included_agents)
                    one_map_dynamic_result["Q_VALUE"] = self.field_dict[(1,1,1,1,1)][(0,0)]
                    evaluation_results[map_dynamic] = one_map_dynamic_result
                    continue


                for agent in list_of_included_agents:

                    game_map.HOMOGEN_DYNAMIC = map_dynamic
                    game_map.TRAINING = True
                    self.q_field_dict = self.transfer_agents[agent]
                    
                    self.policy_q_evaluation_to_environment(game_map)

                    self.current_transfer_agents[agent] = copy.deepcopy(self.q_function_to_environment)



                CURRENT_DYNAMIC = ()
                BEST_AGENT_DYNAMIC = ()
                BEST_AGENT_NAME = ()
                DIFFERENCE_VALUE = ()


                j = 0
                while True:
                    delta = 0.0
                    for game_state, position_values in self.q_evaluate.items():
                        for field_position, _ in position_values.items():
                            #if game_state == (1,0,0,1,0):
                            #    print("")
                            if game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                                continue
                            old_value = self.q_evaluate[game_state][field_position] 
                          
                            best_agent_value = float("-inf")
                            #best_agent_move = Move.DOWN
                            best_agent_name = ""
                            for agent in list(self.current_transfer_agents.keys()):
                                q_value = self.current_transfer_agents[agent]
                                max_value = float("-inf")
                                max_action = Move.DOWN
                                for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                                    value_for_action = q_value[game_state][field_position][action]
                                    if value_for_action > max_value:
                                        max_value = value_for_action
                                        max_action = action
                                
                                if max_value > best_agent_value:
                                    best_agent_value = max_value
                                    best_agent_move = max_action
                                    best_agent_name = agent
                            
                            
                            # q_value = self.transfer_agents[best_agent_name]
                            # max_value = float("-inf")
                            # max_action = Move.DOWN
                            # for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                            #     value_for_action = q_value[game_state][field_position][action]
                            #     if value_for_action > max_value:
                            #         max_value = value_for_action
                            #         max_action = action



                            new_value = self.calculate_q_evaluation_value(best_agent_move,field_position,game_map,game_state)
                            self.q_evaluate[game_state][field_position] = new_value
                            delta += np.abs(old_value - new_value)
                    
                    print("delta: ", delta)
                    print("round", j)
                    j +=1
                    if delta < 1e-3 or j>ITERATION:##TO CHANGE
                        break

                one_map_dynamic_result = {}
                agent_q_values = {}
                for agent, q_values in self.current_transfer_agents.items():
                    agent_q_values[agent] = np.max(list(q_values[(1,1,1,1,1)][(0,0)].values()))

                one_map_dynamic_result["AGENT_Q_VALUES"] = agent_q_values
                one_map_dynamic_result["COMBINATION"] = str(list_of_included_agents)
                one_map_dynamic_result["Q_VALUE"] = self.q_evaluate[(1,1,1,1,1)][(0,0)]
                evaluation_results[map_dynamic] = one_map_dynamic_result
            
            combination_result[value_in_dictionary] = evaluation_results
            value_in_dictionary +=1

        self.save_combination_evaluation_result(combination_result)
        self.evaluation_score = combination_result



    def evaluate_GPI1(self, game_map):
        ### train agents
        #AGENTS = [0.4,0.6,0.8,0.9]
        AGENTS = [0.6,0.8]
        self.transfer_agents = {}
        for main_direction in AGENTS:
            half = round((1 - main_direction)/2,2)
            new_dynamic = (main_direction,half,half)
            game_map.resetMap()

            game_map.TRAINING = True
            game_map.HOMOGEN_DYNAMIC = new_dynamic

            self.learn_environment(game_map)

            self.transfer_agents[main_direction] = copy.deepcopy(self.q_field_dict)

        ### evaluate combinations of agents
        
        combination_result = {}
        value_in_dictionary = 0
        posible_combination = []
        agent_list = list(self.transfer_agents.keys())
        for number_of_agents in range(1,len(agent_list)+1):
            for combination in list(comb.combinations(agent_list, number_of_agents)):
                posible_combination.append(combination)
        
        posible_combination.append([-1])

        for combination in posible_combination:
            list_of_included_agents = list(combination)
            # min_dynamic = 0.01
            # max_dynamic = 1
            min_dynamic = 0.2
            max_dynamic = 1
            evaluation_results = {}
            self.current_transfer_agents = {}
            for direction in np.arange(min_dynamic,max_dynamic, 0.02):
                
                main_direction = round(direction,2)
                print("COMBINATION", list_of_included_agents, " main direction", direction)
                half = round((1 - main_direction)/2,2)
                map_dynamic = (main_direction,half,half)

                if -1 in combination:
                    game_map.HOMOGEN_DYNAMIC = map_dynamic
                    game_map.TRAINING = True
                    self.learn_environment(game_map)
                    one_map_dynamic_result = {}
                    agent_q_values = {}
                    for agent, q_values in self.current_transfer_agents.items():
                        agent_q_values[agent] = np.max(list(q_values[(1,1,1,1,1)][(0,0)].values()))

                    one_map_dynamic_result["AGENT_Q_VALUES"] = agent_q_values
                    one_map_dynamic_result["COMBINATION"] = str(list_of_included_agents)
                    one_map_dynamic_result["Q_VALUE"] = self.field_dict[(1,1,1,1,1)][(0,0)]
                    evaluation_results[map_dynamic] = one_map_dynamic_result
                    continue


                for agent in list_of_included_agents:

                    game_map.HOMOGEN_DYNAMIC = map_dynamic
                    game_map.TRAINING = True
                    self.q_field_dict = self.transfer_agents[agent]
                    
                    self.policy_q_evaluation_to_environment(game_map)

                    self.current_transfer_agents[agent] = copy.deepcopy(self.q_function_to_environment)



                CURRENT_DYNAMIC = ()
                BEST_AGENT_DYNAMIC = ()
                BEST_AGENT_NAME = ()
                DIFFERENCE_VALUE = ()


                j = 0
                while True:
                    delta = 0.0
                    for game_state, position_values in self.q_evaluate.items():
                        for field_position, _ in position_values.items():
                            #if game_state == (1,0,0,1,0):
                            #    print("")
                            if game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                                continue
                            old_value = self.q_evaluate[game_state][field_position] 
                          
                            best_agent_value = float("-inf")
                            #best_agent_move = Move.DOWN
                            best_agent_name = ""
                            for agent in list(self.current_transfer_agents.keys()):
                                q_value = self.current_transfer_agents[agent]
                                max_value = float("-inf")
                                max_action = Move.DOWN
                                for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                                    value_for_action = q_value[game_state][field_position][action]
                                    if value_for_action > max_value:
                                        max_value = value_for_action
                                        max_action = action
                                
                                if max_value > best_agent_value:
                                    best_agent_value = max_value
                                    best_agent_move = max_action
                                    best_agent_name = agent
                            
                            
                            q_value = self.transfer_agents[best_agent_name]
                            max_value = float("-inf")
                            max_action = Move.DOWN
                            for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                                value_for_action = q_value[game_state][field_position][action]
                                if value_for_action > max_value:
                                    max_value = value_for_action
                                    max_action = action



                            new_value = self.calculate_q_evaluation_value(max_action,field_position,game_map,game_state)
                            self.q_evaluate[game_state][field_position] = new_value
                            delta += np.abs(old_value - new_value)
                    
                    print("delta: ", delta)
                    print("round", j)
                    j +=1
                    if delta < 1e-3 or j>ITERATION:##TO CHANGE
                        break

                one_map_dynamic_result = {}
                agent_q_values = {}
                for agent, q_values in self.current_transfer_agents.items():
                    agent_q_values[agent] = np.max(list(q_values[(1,1,1,1,1)][(0,0)].values()))

                one_map_dynamic_result["AGENT_Q_VALUES"] = agent_q_values
                one_map_dynamic_result["COMBINATION"] = str(list_of_included_agents)
                one_map_dynamic_result["Q_VALUE"] = self.q_evaluate[(1,1,1,1,1)][(0,0)]
                evaluation_results[map_dynamic] = one_map_dynamic_result
            
            combination_result[value_in_dictionary] = evaluation_results
            value_in_dictionary +=1

        self.save_combination_evaluation_result(combination_result)
        self.evaluation_score = combination_result




    def policy_q_evaluation_to_environment(self,game_map):
        i = 0 
        while True:
            delta = 0.0
            for game_state, position_values in self.q_evaluate.items():
                for field_position, value in position_values.items():
                    if game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                        continue
                    old_value = self.q_evaluate[game_state][field_position] 
                    max_value = float("-inf")
                    max_action = Move.DOWN
                    for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                        value_for_action = self.q_field_dict[game_state][field_position][action]
                        if value_for_action > max_value:
                            max_value = value_for_action
                            max_action = action

                    new_value = self.calculate_q_evaluation_value(max_action,field_position,game_map,game_state)     
                    self.q_evaluate[game_state][field_position] = new_value
                    delta += np.abs(old_value - new_value)
            
            print(delta)
            i +=1 
            if delta < 1e-3 or i > ITERATION:#TO CHANGE
               break

        for game_state, position_values in self.q_function_to_environment.items():
            for field_position, q_dict in position_values.items():
                for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                    if game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                        continue
                    q_dict[action] = self.calculate_q_field_value_environment(action, field_position,game_map,game_state)





    def calculate_q_field_value_environment(self,action,field_position,game_map,game_state):
        field_sort_probabilities = game_map.get_field_dynamic(field_position)
        
        action_maping = {
            Move.UP : {Move.UP : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.DOWN : {Move.DOWN : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.LEFT : {Move.LEFT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]},
            Move.RIGHT : {Move.RIGHT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]}
        }

        if game_map.field_dict[field_position].field_sort == FieldSort.END:
            return game_map.take_reward_while_learning(game_state,field_position)


        if game_map.is_there_reward(game_state,field_position):
            max_value = float("-inf")
            reward = 0
            for cur_game_state, position_values in self.q_evaluate.items():
                if game_map.is_there_not_reward(cur_game_state,field_position,game_state):
                    value = position_values[field_position]
                    if value > max_value:
                        max_value = value
                        reward = game_map.take_reward_while_learning(game_state,field_position)
            return max_value + reward

        value_sum = 0.0
        for direction, probabilities in action_maping[action].items():
            if game_map.is_move_allowed(field_position,direction):
                new_position = (field_position[0] + direction.value[0],field_position[1] + direction.value[1])
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * game_map.take_reward_while_learning(game_state,field_position)
                else:
                    value_sum += probabilities * (FieldReward.NONE.value + self.gamma * self.q_evaluate[game_state][new_position])
            else:
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * game_map.take_reward_while_learning(game_state,field_position)
                else:
                    value_sum += probabilities * (FieldReward.NONE.value + self.gamma * self.q_evaluate[game_state][field_position]) 
        return value_sum




    def save_result(self, evaluation_results):
        time_for_path = datetime.now()
        path_time = time_for_path.strftime("%Y%m%d_%H%M%S")
        path = EXPERIMENT_RESULT_PATH + "result_" + path_time + ".json"
        dict_to_save = evaluation_results
        with open(path, 'w') as outfile:
            json.dump(json.dumps(dict_to_save), outfile)


    def learn_environment(self,game_map):
        i = 0
        while True:
            delta = 0.0
            for game_state, position_values in self.field_dict.items():
                for field_position, value in position_values.items():
                    if game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                        continue
                    old_value = self.field_dict[game_state][field_position]
                    max_value = float("-inf")
                    for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                        value_for_action = self.calculate_field_value(action,field_position,game_map,game_state)
                        if value_for_action > max_value:
                            max_value = value_for_action
                    self.field_dict[game_state][field_position] = max_value
                    delta += np.abs(old_value - max_value)
            
            print(delta)
            i +=1
            if delta < 1e-3 or i>ITERATION:##TO CHANGE
               break 

        for game_state, position_values in self.q_field_dict.items():
            for field_position, q_dict in position_values.items():
                for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                    if game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                        continue
                    q_dict[action] = self.calculate_q_field_value(action, field_position,game_map,game_state)
            
               
     
    def calculate_field_value(self,action,field_position,game_map,game_state):
        field_sort_probabilities = game_map.get_field_dynamic(field_position)
        
        action_maping = {
            Move.UP : {Move.UP : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.DOWN : {Move.DOWN : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.LEFT : {Move.LEFT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]},
            Move.RIGHT : {Move.RIGHT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]}
        }

        
        if game_map.field_dict[field_position].field_sort == FieldSort.END:
            return game_map.take_reward_while_learning(game_state,field_position)

        if game_map.is_there_reward(game_state,field_position):
            max_value = float("-inf")
            reward = 0
            for cur_game_state, position_values in self.field_dict.items():
                if game_map.is_there_not_reward(cur_game_state,field_position,game_state):
                    value = position_values[field_position]
                    if value > max_value:
                        max_value = value
                        reward = game_map.take_reward_while_learning(game_state,field_position)
            return max_value + reward
        
        value_sum = 0.0
        for direction, probabilities in action_maping[action].items():
            if game_map.is_move_allowed(field_position,direction):
                new_position = (field_position[0] + direction.value[0],field_position[1] + direction.value[1])
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * FieldReward.NONE.value
                else:
                    value_sum += probabilities * (FieldReward.NONE.value + self.gamma * self.field_dict[game_state][new_position])
            else:
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * FieldReward.NONE.value
                else:
                    value_sum += probabilities * (FieldReward.NONE.value + self.gamma * self.field_dict[game_state][field_position])
        return value_sum
        


    def calculate_q_field_value(self,action,field_position,game_map,game_state):
        field_sort_probabilities = game_map.get_field_dynamic(field_position)
        
        action_maping = {
            Move.UP : {Move.UP : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.DOWN : {Move.DOWN : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.LEFT : {Move.LEFT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]},
            Move.RIGHT : {Move.RIGHT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]}
        }

        if game_map.field_dict[field_position].field_sort == FieldSort.END:
            return game_map.take_reward_while_learning(game_state,field_position)


        if game_map.is_there_reward(game_state,field_position):
            max_value = float("-inf")
            reward = 0
            for cur_game_state, position_values in self.field_dict.items():
                if game_map.is_there_not_reward(cur_game_state,field_position,game_state):
                    value = position_values[field_position]
                    if value > max_value:
                        max_value = value
                        reward = game_map.take_reward_while_learning(game_state,field_position)
            return max_value + reward

        value_sum = 0.0
        for direction, probabilities in action_maping[action].items():
            if game_map.is_move_allowed(field_position,direction):
                new_position = (field_position[0] + direction.value[0],field_position[1] + direction.value[1])
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * game_map.take_reward_while_learning(game_state,field_position)
                else:
                    value_sum += probabilities * (FieldReward.NONE.value + self.gamma * self.field_dict[game_state][new_position])
            else:
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * game_map.take_reward_while_learning(game_state,field_position)
                else:
                    value_sum += probabilities * (FieldReward.NONE.value + self.gamma * self.field_dict[game_state][field_position]) 
        return value_sum

    
    








############################################################################################


    def policy_q_evaluation(self,game_map):
        evaluation_results = {}
        posible_combination = []
        agent_list = list(self.q_values_meta.values())
        for number_of_agents in range(1,len(agent_list)+1):
            for combination in list(comb.combinations(agent_list, number_of_agents)):
                posible_combination.append(combination)
        
        for combination in posible_combination:
            list_of_included_agents = list(combination)
            i = 0
            while True:
                delta = 0.0
                for game_state, position_values in self.q_evaluate.items():
                    for field_position, value in position_values.items():
                        #if game_state == (1,0,0,1,0):
                        #    print("")
                        if game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                            continue
                        old_value = self.q_evaluate[game_state][field_position] 

                        curent_dinamic = game_map.get_field_dynamic(field_position)
                        best_dinamic = ""
                        min_difference = float("inf")
                        for env_dinamic, name in self.q_values_meta.items():
                            if name in list_of_included_agents:
                                difference = self.calculate_cullbac_leibler(curent_dinamic,env_dinamic)
                                if min_difference > np.abs(difference):
                                    min_difference = np.abs(difference)
                                    best_dinamic = name
                        q_value = self.q_values[best_dinamic]
                        max_value = float("-inf")
                        max_action = Move.DOWN
                        for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                            value_for_action = q_value[game_state][field_position][action]
                            if value_for_action > max_value:
                                max_value = value_for_action
                                max_action = action

                        new_value = self.calculate_q_evaluation_value(max_action,field_position,game_map,game_state)
                        self.q_evaluate[game_state][field_position] = new_value
                        delta += np.abs(old_value - new_value)
                
                print("delta: ", delta)
                print("round", i)
                i +=1
                if delta < 1e-3 or i > 700:
                    break
            print("Done with: ", str(combination) + " combination")
            evaluation_results[combination] = self.q_evaluate[(1,1,1,1,1)][(0,0)]
        
        self.save_evaluation_result(evaluation_results)
        self.evaluation_score = evaluation_results
    


    def policy_q_evaluation_homogen_dinamic(self,game_map):
        combination_result = {}
        value_in_dictionary = 0
        posible_combination = []
        agent_list = list(self.q_values_meta.values())
        for number_of_agents in range(1,len(agent_list)+1):
            for combination in list(comb.combinations(agent_list, number_of_agents)):
                posible_combination.append(combination)
        
        for combination in posible_combination:
            list_of_included_agents = list(combination)
            min_dynamic = 0.01
            max_dynamic = 1
            evaluation_results = {}
            for i in np.arange(min_dynamic,max_dynamic, 0.01):
                main_direction = round(i,2)
                if main_direction * 100 % 2 != 0:
                    continue
                half = round((1 - main_direction)/2,2)
                map_dynamic = (main_direction,half,half)
                game_map.HOMOGEN_DYNAMIC = map_dynamic

                CURRENT_DYNAMIC = ()
                BEST_AGENT_DYNAMIC = ()
                BEST_AGENT_NAME = ()
                DIFFERENCE_VALUE = ()


                i = 0
                while True:
                    delta = 0.0
                    for game_state, position_values in self.q_evaluate.items():
                        for field_position, _ in position_values.items():
                            #if game_state == (1,0,0,1,0):
                            #    print("")
                            if game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                                continue
                            old_value = self.q_evaluate[game_state][field_position] 

                            curent_dinamic = game_map.get_field_dynamic(field_position)
                            best_dinamic = ""
                            min_difference = float("inf")
                            for env_dinamic, name in self.q_values_meta.items():
                                if name in list_of_included_agents:
                                    difference = self.calculate_cullbac_leibler(curent_dinamic,env_dinamic)
                                    if min_difference > np.abs(difference):
                                        min_difference = np.abs(difference)
                                        best_dinamic = name
                                        CURRENT_DYNAMIC = curent_dinamic
                                        BEST_AGENT_DYNAMIC = env_dinamic
                                        BEST_AGENT_NAME = name
                                        DIFFERENCE_VALUE = min_difference

                            q_value = self.q_values[best_dinamic]
                            max_value = float("-inf")
                            max_action = Move.DOWN
                            for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                                value_for_action = q_value[game_state][field_position][action]
                                if value_for_action > max_value:
                                    max_value = value_for_action
                                    max_action = action

                            new_value = self.calculate_q_evaluation_value(max_action,field_position,game_map,game_state)
                            self.q_evaluate[game_state][field_position] = new_value
                            delta += np.abs(old_value - new_value)
                    
                    print("delta: ", delta)
                    print("round", i)
                    i +=1
                    if delta < 1e-3 or i>1000:
                        break

                one_map_dynamic_result = {}
                one_map_dynamic_result["CURRENT_DYNAMIC"] =  CURRENT_DYNAMIC
                one_map_dynamic_result["BEST_AGENT_DYNAMIC"] =  BEST_AGENT_DYNAMIC
                one_map_dynamic_result["BEST_AGENT_NAME"] =  BEST_AGENT_NAME
                one_map_dynamic_result["DIFFERENCE_VALUE"] = DIFFERENCE_VALUE 
                one_map_dynamic_result["COMBINATION"] = combination
                one_map_dynamic_result["Q_VALUE"] = self.q_evaluate[(1,1,1,1,1)][(0,0)]
                evaluation_results[map_dynamic] = one_map_dynamic_result
            

            for env_dinamic, name in self.q_values_meta.items():
                if name in list_of_included_agents:
                    max_q_value = evaluation_results[env_dinamic]["Q_VALUE"]
                    for map_dynamic, one_result in evaluation_results.items():
                        if name == one_result["BEST_AGENT_NAME"]:
                            one_result["NORMALIZED_REWARD"] = round(one_result["Q_VALUE"]/max_q_value,3)
                            one_result["BEST_AGENT_Q_VALUE"] = max_q_value

            combination_result[value_in_dictionary] = evaluation_results
            value_in_dictionary +=1

        self.save_combination_evaluation_result(combination_result)
        self.evaluation_score = evaluation_results



    def save_combination_evaluation_result(self, cominations_evaluation):
        time_for_path = datetime.now()
        path_time = time_for_path.strftime("%Y%m%d_%H%M%S")
        path = EXPERIMENT_RESULT_PATH + "result_" + path_time + ".json"
        combination_to_save = {}
        for value, evaluation_results in cominations_evaluation.items():
            dict_to_save = {}
            for combination, expected_reward in evaluation_results.items():
                dict_to_save[str(combination)] = expected_reward
            combination_to_save[value] = dict_to_save

        with open(path, 'w') as outfile:
            json.dump(json.dumps(combination_to_save), outfile)


    def save_evaluation_result(self, evaluation_results):
        time_for_path = datetime.now()
        path_time = time_for_path.strftime("%Y%m%d_%H%M%S")
        path = EXPERIMENT_RESULT_PATH + "result_" + path_time + ".json"
        dict_to_save = {}
        for combination, expected_reward in evaluation_results.items():
            dict_to_save[str(combination)] = expected_reward

        with open(path, 'w') as outfile:
            json.dump(json.dumps(dict_to_save), outfile)


    def calculate_q_evaluation_value(self,action,field_position,game_map,game_state):
        field_sort_probabilities = game_map.get_field_dynamic(field_position)
        
        action_maping = {
            Move.UP : {Move.UP : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.DOWN : {Move.DOWN : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.LEFT : {Move.LEFT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]},
            Move.RIGHT : {Move.RIGHT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]}
        }

        if game_map.field_dict[field_position].field_sort == FieldSort.END:
            return game_map.take_reward_while_learning(game_state,field_position)

        if game_map.is_there_reward(game_state,field_position):
            max_value = float("-inf")
            reward = 0
            for cur_game_state, position_values in self.q_evaluate.items():
                if game_map.is_there_not_reward(cur_game_state,field_position,game_state):
                    value = position_values[field_position]
                    if value > max_value:
                        max_value = value
                        reward = game_map.take_reward_while_learning(game_state,field_position)
            return max_value + reward

        value_sum = 0.0
        for direction, probabilities in action_maping[action].items():
            if game_map.is_move_allowed(field_position,direction):
                new_position = (field_position[0] + direction.value[0],field_position[1] + direction.value[1])
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * game_map.take_reward_while_learning(game_state,field_position)
                else:
                    value_sum += probabilities * (FieldReward.NONE.value + self.gamma * self.q_evaluate[game_state][new_position])
            else:
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * game_map.take_reward_while_learning(game_state,field_position)
                else:
                    value_sum += probabilities * (FieldReward.NONE.value + self.gamma * self.q_evaluate[game_state][field_position]) 
        return value_sum


    def load_q_agents(self):
        for agent_name in AGENT_Q_VALUES:
            path= os.path.join(AGENT_PATH, agent_name + ".json")
            with open(path, 'r') as inputfile:
                string = inputfile.read()
            map_dict = {}
            load_dict = json.loads(json.loads(string))
            for game_state_string, postion_value in load_dict.items():
                game_state = from_string_to_tuple(game_state_string)
                position_dict = {}
                
                for field_position_string, q_dict_to_load in postion_value.items():
                    q_dict = {}
                    q_dict[Move.UP] = q_dict_to_load["UP"]
                    q_dict[Move.DOWN] = q_dict_to_load["DOWN"]
                    q_dict[Move.LEFT] = q_dict_to_load["LEFT"]
                    q_dict[Move.RIGHT] = q_dict_to_load["RIGHT"]
                    position_dict[from_string_to_tuple(field_position_string)] = q_dict
                    
                map_dict[game_state] = position_dict
            name_to_save = agent_name.split("_")[0]
            self.q_values[name_to_save] =  map_dict

            meta_path = os.path.join(AGENT_PATH, agent_name + "_meta.json")
            with open(meta_path, 'r') as inputfile:
                string = inputfile.read()
            load_dict = json.loads(json.loads(string))
            self.q_values_meta[tuple(load_dict["env_dinamic"])] = name_to_save

        for agent_name, q_value in self.q_values.items():
            for game_state, field_dict in q_value.items():
                field_dict_to_save = {}
                for field_position, _ in field_dict.items():
                    field_dict_to_save[field_position] = 0
                self.q_evaluate[game_state] = field_dict_to_save        
            break

    def reset_agent(self):
        self.position = (0,0)
        self.move_number = 0

    def printAgent(self,screen):
        screen.blit(playerimg,(AGENT_X + self.position[1]*32,AGENT_Y + self.position[0]*32))

    def print_policy_Q_MAX(self,screen, game_map):
        for position, field in game_map.field_dict.items():
            max_value = float("-inf")
            max_move = Move.DOWN
            if game_map.field_dict[position].field_sort.name in self.q_values:
                q_value = self.q_values[game_map.field_dict[position].field_sort.name]
                for move,value in q_value[game_map.get_reward_vector()][position].items():
                    if value > max_value:
                        max_move = move
                        max_value = value          
            else:
                for agent_name, q_value in self.q_values.items():
                    max_value = float("-inf")
                    max_move = Move.DOWN
                    for move,value in q_value[game_map.get_reward_vector()][position].items():
                        if value > max_value:
                            max_move = move
                            max_value = value

            field.print_field_with_policy(screen,max_move)

    def print_policy(self,screen, game_map):
        for field_position, field in game_map.field_dict.items():
            if game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                field.print_field_with_policy(screen,Move.UP)
                continue
            curent_dinamic = game_map.get_field_dynamic(field_position)
            best_dinamic = ""
            min_difference = float("inf")
            for env_dinamic, name in self.q_values_meta.items():
                difference = self.calculate_cullbac_leibler(curent_dinamic,env_dinamic)
                if min_difference > np.abs(difference):
                    min_difference = np.abs(difference)
                    best_dinamic = name
            q_value = self.q_values[best_dinamic]
            max_value = float("-inf")
            max_action = Move.DOWN
            for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                value_for_action = q_value[game_map.get_reward_vector()][field_position][action]
                if value_for_action > max_value:
                    max_value = value_for_action
                    max_action = action

            field.print_field_with_policy(screen,max_action)
    
    def print_policy_table(self,screen, game_map):
        table_line_dict = {
            "horizontal" : [(40,320), (752,320)],
            "vertical" : [(80,290), (80,720)],
        }

        for line, start_end in table_line_dict.items():
            pygame.draw.line(screen,color=(100,100,100),start_pos=start_end[0], end_pos=start_end[1],width=2)

        
        for i in range(1,17):
            position_x = (80 + i*42)
            if i % 4 == 0:
                pygame.draw.line(screen,color=(100,100,100),start_pos=(position_x,290), end_pos=(position_x,720),width=2)
            else:
                pygame.draw.line(screen,color=(100,100,100),start_pos=(position_x,300), end_pos=(position_x,720),width=1)

        for i in range(1,26):
            position_y = (320 + i*16)
            if i % 5 == 0:
                pygame.draw.line(screen,color=(100,100,100),start_pos=(40,position_y), end_pos=(752,position_y),width=2)
            else:
                pygame.draw.line(screen,color=(100,100,100),start_pos=(40,position_y), end_pos=(752,position_y),width=1)


        color = (100,100,100)
        font = pygame.font.Font("freesansbold.ttf",11)
        position_x = 86
        position_y = 324
        start_x = position_x
        field_position_x = position_x - 37
        field_position_y = position_y
        for x in range(0,5):
            for y in range(0,5):
                field_position = (x,y)
                value = font.render(str(field_position),True,color)
                screen.blit(value,(field_position_x,field_position_y))

                for agent_name, q_value in self.q_values.items():
                    q_dict = q_value[game_map.get_reward_vector()][field_position]
                    for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                        value = q_dict[action]
                        if np.abs(value) > 999:
                            value = round(value)
                        elif np.abs(value) > 99:
                            value = round(value,1)
                        elif np.abs(value) > 9:
                            value = round(value,2)
                        else:
                            value = round(value,3)
                        value = font.render(str(value),True,color)
                        screen.blit(value,(position_x,position_y))
                        position_x = position_x + 42
                
                position_x = start_x
                position_y = position_y + 16
                field_position_y = field_position_y + 16

        agent_name_x = 147   
        agent_name_y = 275

        action_x = 85
        action_y = 305
        for agent_name, q_value in self.q_values.items():
            value = font.render(agent_name[:10],True,color)
            screen.blit(value,(agent_name_x,agent_name_y))
            agent_name_x = agent_name_x + 168
            for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                value = action.name
                if value == "UP":
                    value = font.render("  " + value,True,color)
                else:
                    value = font.render(value,True,color)
                screen.blit(value,(action_x,action_y))
                action_x = action_x + 42
                
        font = pygame.font.Font("freesansbold.ttf",16)
        value = font.render(str(game_map.get_reward_vector()),True,color)
        screen.blit(value,(370,220))
            
         
    def print_state(self,screen,game_map):
        color = (100,100,100)
        screen.blit(playerimg,(920,300))
        font = pygame.font.Font("freesansbold.ttf",32)
        value = font.render(str(self.position),True,color)
        screen.blit(value,(970,300))

        field_sort_images = {
            FieldSort.GRASS : grassimg,
            FieldSort.ICE: iceroadimg,
            FieldSort.SUMPF: sumpfimg,
            FieldSort.BAHN: bahnimg,
            FieldSort.END: endcastleimg 
        }

        icon_x = 980
        icon_y = 450
        screen.blit(field_sort_images[game_map.field_dict[self.position].field_sort],(icon_x, icon_y))


        screen.blit(lefticon,(icon_x-33, icon_y))
        screen.blit(upicon,(icon_x, icon_y-33))
        screen.blit(righticon,(icon_x+33, icon_y))
        screen.blit(downicon,(icon_x, icon_y+33))


        actions = {
            Move.UP : (icon_x-30,icon_y-60),
            Move.LEFT : (icon_x-150,icon_y+10),
            Move.RIGHT : (icon_x+80,icon_y+10),
            Move.DOWN : (icon_x-30,icon_y+80),
        }

        font = pygame.font.Font("freesansbold.ttf",16)
        for action,position in actions.items():
            max_value = float("-inf")
            agent = ""
            if game_map.field_dict[self.position].field_sort.name in self.q_values:
                q_value = self.q_values[game_map.field_dict[self.position].field_sort.name]
                value = q_value[game_map.get_reward_vector()][self.position][action]
                if value > max_value:
                    max_value = value
                    agent = game_map.field_dict[self.position].field_sort.name
            else:
                for agent_name, q_value in self.q_values.items():
                    value = q_value[game_map.get_reward_vector()][self.position][action]
                    if value > max_value:
                        max_value = value
                        agent = agent_name
            
            if np.abs(max_value) > 999:
                max_value = round(max_value)
            elif np.abs(max_value) > 99:
                max_value = round(max_value,1)
            elif np.abs(max_value) > 9:
                max_value = round(max_value,2)
            else:
                max_value = round(max_value,3)
            value = font.render(agent + ": " + str(max_value),True,color)
            screen.blit(value,position)


        max_value = float("-inf")
        max_move = Move.DOWN
        agent = ""
        if game_map.field_dict[self.position].field_sort.name in self.q_values:
            q_value = self.q_values[game_map.field_dict[self.position].field_sort.name]
            for move,value in q_value[game_map.get_reward_vector()][self.position].items():
                if value > max_value:
                    max_move = move
                    max_value = value
                    agent = game_map.field_dict[self.position].field_sort.name
        else:
            for agent_name, q_value in self.q_values.items():
                for move,value in q_value[game_map.get_reward_vector()][self.position].items():
                    if value > max_value:
                        max_move = move
                        max_value = value
                        agent = agent_name

        field_policy = {
                Move.UP : upicon,
                Move.DOWN: downicon,
                Move.LEFT: lefticon,
                Move.RIGHT: righticon
            }
        if np.abs(max_value) > 999:
            max_value = round(max_value)
        elif np.abs(max_value) > 99:
            max_value = round(max_value,1)
        elif np.abs(max_value) > 9:
            max_value = round(max_value,2)
        else:
            max_value = round(max_value,3)
        value = font.render(agent + ": " + str(max_value),True,color)
        screen.blit(value,((920 + 50,icon_y+160)))
        screen.blit(field_policy[max_move], (920,icon_y+150))

    def print_optimal_score(self, screen):
        color = (100,100,100)
        font = pygame.font.Font("freesansbold.ttf",32)
        #score = font.render("Optima V: " + str(round(self.value_function_evaluate[(1,1,1,1,1)][(0,0)],3)),True,color)
        #screen.blit(score,(810,170))
        score = font.render("Optima Q: " + str(round(self.q_evaluate[(1,1,1,1,1)][(0,0)],3)),True,color)
        screen.blit(score,(810,170))


class VAgent():
    def __init__(self, map_size, reward_vector):
        self.is_q_value = True
        self.gamma = 0.9999
        self.move_number = 0
        self.position = (0,0)
        self.game_field_size = map_size
        field_value_init = [[0 for el in range(len(reward_vector))] for it in range(2**len(reward_vector))]
        for i in range(len(reward_vector)):
            flag = False
            count = 0
            step = 2**(len(reward_vector)-i-1)
            for row in range(2**len(reward_vector)):        
                if count % step == 0:
                    flag = not flag
                if flag:
                    field_value_init[row][i] = 1 
                count +=1

        self.field_dict = {}
        self.q_field_dict = {}
        for combination in field_value_init:
            v_position_dict = {}
            q_position_dict = {}
            for x_index in range(map_size[0]):
                for y_index in range(map_size[1]):
                    v_position_dict[(x_index,y_index)] = 0
                    q_dict = {}
                    q_dict[Move.UP] = 0
                    q_dict[Move.DOWN] = 0
                    q_dict[Move.LEFT] = 0
                    q_dict[Move.RIGHT] = 0
                    q_position_dict[(x_index,y_index)] = q_dict
         
            self.field_dict[tuple(combination)] = v_position_dict
            self.q_field_dict[tuple(combination)] = q_position_dict
            self.value_function_evaluate = copy.deepcopy(self.field_dict)
            #self.q_function_evaluate = copy.deepcopy(self.q_field_dict)
            self.q_function_evaluate = copy.deepcopy(self.field_dict)

    def moveAgent(self, move : Move):
        self.position = (self.position[0] + move.value[0],self.position[1] + move.value[1])
    
        
    def getMove(self,game_map):
        self.move_number+=1
        if self.is_q_value:
            return self.getQMove(game_map)
        else:
            return self.getVMove(game_map)

    def chooseRandomMove(self, action, probabilities = [0.8, 0.1, 0.1]):
        if action == Move.UP:
            return np.random.choice([Move.UP, Move.LEFT, Move.RIGHT], p=probabilities)
        if action == Move.DOWN:
            return np.random.choice([Move.DOWN, Move.LEFT, Move.RIGHT], p=probabilities)
        if action == Move.LEFT:
            return np.random.choice([Move.LEFT, Move.UP, Move.DOWN], p=probabilities)
        if action == Move.RIGHT:
            return np.random.choice([Move.RIGHT,Move.UP, Move.DOWN], p=probabilities)


    def getVMove(self,game_map):
        max_value = float("-inf")
        max_move = Move.DOWN
        for move in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
            if game_map.is_move_allowed(self.position,move):
                new_position = (self.position[0] + move.value[0],self.position[1] + move.value[1]) 
                value = self.field_dict[game_map.get_reward_vector()][new_position]
                if value > max_value:
                    max_move = move
                    max_value = value
            
        field_sort_probabilities = game_map.get_field_dynamic(self.position)
        max_move = self.chooseRandomMove(max_move,[field_sort_probabilities[0],field_sort_probabilities[1],field_sort_probabilities[2]])
        return max_move

    def getQMove(self,game_map):
        max_value = float("-inf")
        max_move = Move.DOWN
        for move,value in self.q_field_dict[game_map.get_reward_vector()][self.position].items():
            if value > max_value:
                max_move = move
                max_value = value
            
        field_sort_probabilities = game_map.get_field_dynamic(self.position)
        max_move = self.chooseRandomMove(max_move,[field_sort_probabilities[0],field_sort_probabilities[1],field_sort_probabilities[2]])
        return max_move

    def learn_environment(self,game_map):
        while True:
            delta = 0.0

            for game_state, position_values in self.field_dict.items():
                for field_position, value in position_values.items():
                    if game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                        continue
                    old_value = self.field_dict[game_state][field_position]
                    max_value = float("-inf")
                    for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                        #if game_map.is_move_allowed(field_position,action):
                        value_for_action = self.calculate_field_value(action,field_position,game_map,game_state)
                        if value_for_action > max_value:
                            max_value = value_for_action
                    self.field_dict[game_state][field_position] = max_value
                    delta += np.abs(old_value - max_value)
            
            print(delta)
            if delta < 1e-3:
               break 

        for game_state, position_values in self.q_field_dict.items():
            for field_position, q_dict in position_values.items():
                for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                    if game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                        continue
                    q_dict[action] = self.calculate_q_field_value(action, field_position,game_map,game_state)
            
               
     
    def calculate_field_value(self,action,field_position,game_map,game_state):
        field_sort_probabilities = game_map.get_field_dynamic(field_position)
        
        action_maping = {
            Move.UP : {Move.UP : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.DOWN : {Move.DOWN : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.LEFT : {Move.LEFT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]},
            Move.RIGHT : {Move.RIGHT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]}
        }

        
        if game_map.field_dict[field_position].field_sort == FieldSort.END:
            return game_map.take_reward_while_learning(game_state,field_position)

        if game_map.is_there_reward(game_state,field_position):
            max_value = float("-inf")
            reward = 0
            for cur_game_state, position_values in self.field_dict.items():
                if game_map.is_there_not_reward(cur_game_state,field_position,game_state):
                    value = position_values[field_position]
                    if value > max_value:
                        max_value = value
                        reward = game_map.take_reward_while_learning(game_state,field_position)
            return max_value + reward
        
        value_sum = 0.0
        for direction, probabilities in action_maping[action].items():
            if game_map.is_move_allowed(field_position,direction):
                new_position = (field_position[0] + direction.value[0],field_position[1] + direction.value[1])
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * FieldReward.NONE.value
                else:
                    value_sum += probabilities * (FieldReward.NONE.value + self.gamma * self.field_dict[game_state][new_position])
            else:
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * FieldReward.NONE.value
                else:
                    value_sum += probabilities * (FieldReward.NONE.value + self.gamma * self.field_dict[game_state][field_position])
        return value_sum
        


    def calculate_q_field_value(self,action,field_position,game_map,game_state):
        field_sort_probabilities = game_map.get_field_dynamic(field_position)
        
        action_maping = {
            Move.UP : {Move.UP : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.DOWN : {Move.DOWN : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.LEFT : {Move.LEFT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]},
            Move.RIGHT : {Move.RIGHT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]}
        }

        if game_map.field_dict[field_position].field_sort == FieldSort.END:
            return game_map.take_reward_while_learning(game_state,field_position)


        if game_map.is_there_reward(game_state,field_position):
            max_value = float("-inf")
            reward = 0
            for cur_game_state, position_values in self.field_dict.items():
                if game_map.is_there_not_reward(cur_game_state,field_position,game_state):
                    value = position_values[field_position]
                    if value > max_value:
                        max_value = value
                        reward = game_map.take_reward_while_learning(game_state,field_position)
            return max_value + reward

        value_sum = 0.0
        for direction, probabilities in action_maping[action].items():
            if game_map.is_move_allowed(field_position,direction):
                new_position = (field_position[0] + direction.value[0],field_position[1] + direction.value[1])
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * game_map.take_reward_while_learning(game_state,field_position)
                else:
                    value_sum += probabilities * (FieldReward.NONE.value + self.gamma * self.field_dict[game_state][new_position])
            else:
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * game_map.take_reward_while_learning(game_state,field_position)
                else:
                    value_sum += probabilities * (FieldReward.NONE.value + self.gamma * self.field_dict[game_state][field_position]) 
        return value_sum

    def policy_v_evaluation(self,game_map):
        while True:
            delta = 0.0
            for game_state, position_values in self.value_function_evaluate.items():
                for field_position, value in position_values.items():
                    if game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                        continue
                    old_value = self.value_function_evaluate[game_state][field_position]
                    max_value = float("-inf")
                    max_action = Move.DOWN
                    for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                        if game_map.is_move_allowed(field_position,action):
                            new_position = (field_position[0] + action.value[0],field_position[1] + action.value[1])
                            value_for_action = self.field_dict[game_state][new_position]
                            if value_for_action > max_value:
                                max_value = value_for_action
                                max_action = action

                    new_value = self.calculate_v_evaluation_value(max_action,field_position,game_map,game_state)

                    
                    self.value_function_evaluate[game_state][field_position] = new_value
                    delta += np.abs(old_value - new_value)
            
            print(delta)
            if delta < 1e-3:
               break
    
    def calculate_v_evaluation_value(self,action,field_position,game_map,game_state):
        field_sort_probabilities = game_map.get_field_dynamic(field_position)
        
        action_maping = {
            Move.UP : {Move.UP : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.DOWN : {Move.DOWN : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.LEFT : {Move.LEFT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]},
            Move.RIGHT : {Move.RIGHT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]}
        }

        if game_map.field_dict[field_position].field_sort == FieldSort.END:
            return game_map.take_reward_while_learning(game_state,field_position)

        if game_map.is_there_reward(game_state,field_position):
            max_value = float("-inf")
            reward = 0
            for cur_game_state, position_values in self.value_function_evaluate.items():
                if game_map.is_there_not_reward(cur_game_state,field_position,game_state):
                    value = position_values[field_position]
                    if value > max_value:
                        max_value = value
                        reward = game_map.take_reward_while_learning(game_state,field_position)
            return max_value + reward

        value_sum = 0.0
        for direction, probabilities in action_maping[action].items():
            if game_map.is_move_allowed(field_position,direction):
                new_position = (field_position[0] + direction.value[0],field_position[1] + direction.value[1])
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * game_map.take_reward_while_learning(game_state,field_position)
                else:
                    value_sum += probabilities * (FieldReward.NONE.value + self.gamma * self.value_function_evaluate[game_state][new_position])
            else:
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * game_map.take_reward_while_learning(game_state,field_position)
                else:
                    value_sum += probabilities * (FieldReward.NONE.value + self.gamma * self.value_function_evaluate[game_state][field_position]) 
        return value_sum

    def policy_q_evaluation(self,game_map):
        while True:
            delta = 0.0
            for game_state, position_values in self.q_function_evaluate.items():
                for field_position, value in position_values.items():
                    if game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                        continue
                    old_value = self.q_function_evaluate[game_state][field_position] 
                    max_value = float("-inf")
                    max_action = Move.DOWN
                    for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                        value_for_action = self.q_field_dict[game_state][field_position][action]
                        if value_for_action > max_value:
                            max_value = value_for_action
                            max_action = action

                    new_value = self.calculate_q_evaluation_value(max_action,field_position,game_map,game_state)     
                    self.q_function_evaluate[game_state][field_position] = new_value
                    delta += np.abs(old_value - new_value)
            
            print(delta)
            if delta < 1e-6:
               break

    def calculate_q_evaluation_value(self,action,field_position,game_map,game_state):
        field_sort_probabilities = game_map.get_field_dynamic(field_position)
        
        action_maping = {
            Move.UP : {Move.UP : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.DOWN : {Move.DOWN : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.LEFT : {Move.LEFT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]},
            Move.RIGHT : {Move.RIGHT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]}
        }

        if game_map.field_dict[field_position].field_sort == FieldSort.END:
            return game_map.take_reward_while_learning(game_state,field_position)

        if game_map.is_there_reward(game_state,field_position):
            max_value = float("-inf")
            reward = 0
            for cur_game_state, position_values in self.q_function_evaluate.items():
                if game_map.is_there_not_reward(cur_game_state,field_position,game_state):
                    value = position_values[field_position]
                    if value > max_value:
                        max_value = value
                        reward = game_map.take_reward_while_learning(game_state,field_position)
            return max_value + reward

        value_sum = 0.0
        for direction, probabilities in action_maping[action].items():
            if game_map.is_move_allowed(field_position,direction):
                new_position = (field_position[0] + direction.value[0],field_position[1] + direction.value[1])
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * game_map.take_reward_while_learning(game_state,field_position)
                else:
                    value_sum += probabilities * (FieldReward.NONE.value + self.gamma * self.q_function_evaluate[game_state][new_position])
            else:
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * game_map.take_reward_while_learning(game_state,field_position)
                else:
                    value_sum += probabilities * (FieldReward.NONE.value + self.gamma * self.q_function_evaluate[game_state][field_position]) 
        return value_sum


    def policy_q_evaluation1(self,game_map):
        while True:
            delta = 0.0
            for game_state, position_values in self.q_function_evaluate.items():
                for field_position, q_dict in position_values.items():
                    if game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                        continue
                    for direction,value in q_dict.items():
                        old_value = self.q_function_evaluate[game_state][field_position][direction]
                        max_value = float("-inf")
                        max_action = Move.DOWN
                        for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                            value_for_action = self.q_field_dict[game_state][field_position][action]
                            if value_for_action > max_value:
                                max_value = value_for_action
                                max_action = action

                        new_value = self.calculate_q_evaluation_value1(max_action,field_position,game_map,game_state)     
                        self.q_function_evaluate[game_state][field_position][direction] = new_value
                        delta += np.abs(old_value - new_value)
            
            print(delta)
            if delta < 1e-6:
               break

    def calculate_q_evaluation_value1(self,action,field_position,game_map,game_state):
        field_sort_probabilities = game_map.get_field_dynamic(field_position)
        
        action_maping = {
            Move.UP : {Move.UP : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.DOWN : {Move.DOWN : field_sort_probabilities[0], Move.LEFT: field_sort_probabilities[1], Move.RIGHT:field_sort_probabilities[2]},
            Move.LEFT : {Move.LEFT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]},
            Move.RIGHT : {Move.RIGHT : field_sort_probabilities[0], Move.UP: field_sort_probabilities[1], Move.DOWN:field_sort_probabilities[2]}
        }

        if game_map.field_dict[field_position].field_sort == FieldSort.END:
            return game_map.take_reward_while_learning(game_state,field_position)

        if game_map.is_there_reward(game_state,field_position):
            max_value = float("-inf")
            reward = 0
            for cur_game_state, position_values in self.q_function_evaluate.items():
                if game_map.is_there_not_reward(cur_game_state,field_position,game_state):
                    for action,value in position_values[field_position].items():
                        if value > max_value:
                            max_value = value
                            reward = game_map.take_reward_while_learning(game_state,field_position)
            return max_value + reward

        value_sum = 0.0
        for direction, probabilities in action_maping[action].items():
            if game_map.is_move_allowed(field_position,direction):
                new_position = (field_position[0] + direction.value[0],field_position[1] + direction.value[1])
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * game_map.take_reward_while_learning(game_state,field_position)
                else:
                    max_value = float("-inf")
                    for action,value in self.q_function_evaluate[game_state][new_position].items():
                        if value > max_value:
                            max_value = value
                    value_sum += probabilities * (FieldReward.NONE.value + self.gamma * max_value)
            else:
                if game_map.field_dict[field_position].field_sort == FieldSort.END:
                    value_sum += probabilities * game_map.take_reward_while_learning(game_state,field_position)
                else:
                    max_value = float("-inf")
                    for action,value in self.q_function_evaluate[game_state][field_position].items():
                        if value > max_value:
                            max_value = value
                    value_sum += probabilities * (FieldReward.NONE.value + self.gamma * max_value) 
        return value_sum
    
    def reset_agent(self):
        self.position = (0,0)
        self.move_number = 0
    
    def save_v_agent(self):
        path= os.path.join(AGENT_PATH, agent_name + ".json")
        dict_to_save = {}
        for key, value in self.field_dict.items():
            map_dict_to_save = {}
            for field_point, field_value in value.items():
                map_dict_to_save[str(field_point)] = field_value
            dict_to_save[str(key)] = map_dict_to_save
        with open(path, 'w') as outfile:
            json.dump(json.dumps(dict_to_save), outfile)

    def load_v_agent(self):
        path= os.path.join(AGENT_PATH, agent_name + ".json")
        with open(path, 'r') as inputfile:
            string = inputfile.read()
        map_dict = {}
        load_dict = json.loads(json.loads(string))
        for game_state_string, postion_value in load_dict.items():
            game_state = from_string_to_tuple(game_state_string)
            position_dict = {}
            print(game_state)
            for field_position_string, field_value in postion_value.items():
                position_dict[from_string_to_tuple(field_position_string)] = field_value
            map_dict[game_state] = position_dict
        self.field_dict =  map_dict



    def save_q_agent(self, game_map):
        agent_name = input("write agent name?")
        path= os.path.join(AGENT_PATH, agent_name + ".json")
        dict_to_save = {}
        for key, value in self.q_field_dict.items():
            map_dict_to_save = {}
            for field_point, q_dict in value.items():
                q_dict_to_save = {}
                for move,value in q_dict.items():
                    q_dict_to_save[move.name] = value
                map_dict_to_save[str(field_point)] = q_dict_to_save
            dict_to_save[str(key)] = map_dict_to_save
        with open(path, 'w') as outfile:
            json.dump(json.dumps(dict_to_save), outfile)

        path_meta= os.path.join(AGENT_PATH, agent_name + "_meta.json")
        dict_to_save = {"env_dinamic": game_map.field_dict[(0,0)].field_sort.value}
        with open(path_meta, 'w') as outfile:
            json.dump(json.dumps(dict_to_save), outfile)

    def load_q_agent(self,agent_name,game_map):
        path= os.path.join(AGENT_PATH, agent_name + ".json")
        with open(path, 'r') as inputfile:
            string = inputfile.read()
        load_dict = json.loads(json.loads(string))
        map_dict = {}
        for game_state_string, postion_value in load_dict.items():
            game_state = from_string_to_tuple(game_state_string)
            position_dict = {}
            
            for field_position_string, q_dict_to_load in postion_value.items():
                q_dict = {}
                q_dict[Move.UP] = q_dict_to_load["UP"]
                q_dict[Move.DOWN] = q_dict_to_load["DOWN"]
                q_dict[Move.LEFT] = q_dict_to_load["LEFT"]
                q_dict[Move.RIGHT] = q_dict_to_load["RIGHT"]
                position_dict[from_string_to_tuple(field_position_string)] = q_dict
                
            map_dict[game_state] = position_dict
        self.q_field_dict =  map_dict

        for game_state, position_values in self.q_field_dict.items():
            for field_position, q_dict in position_values.items():
                max_value = float("-inf")
                for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                    if game_map.field_dict[field_position].field_sort == FieldSort.WALL:
                        max_value = 0
                        continue
                    action_value = self.q_field_dict[game_state][field_position][action]
                    if action_value > max_value:
                        max_value = action_value
                self.field_dict[game_state][field_position] = max_value


    def printAgent(self,screen):
        screen.blit(playerimg,(AGENT_X + self.position[1]*32,AGENT_Y + self.position[0]*32))

    def print_policy(self,screen, gameMap):
        if self.is_q_value:
            q_values = self.q_field_dict[gameMap.get_reward_vector()]
            for position, field in gameMap.field_dict.items():
                position_q_dictionary = q_values[position]
                max_value = float("-inf")
                max_move = Move.UP
                for move, q_value in position_q_dictionary.items():
                    if q_value > max_value:
                        max_move = move
                        max_value = q_value

                field.print_field_with_policy(screen,max_move)
        else:
            values = self.field_dict[gameMap.get_reward_vector()]
            for field_position, value in values.items():
                max_value = float("-inf")
                max_move = Move.DOWN
                for move in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                    if gameMap.is_move_allowed(field_position,move):
                        new_position = (field_position[0] + move.value[0],field_position[1] + move.value[1])
                        value = values[new_position]
                        if value > max_value:
                            max_move = move
                            max_value = value


                gameMap.field_dict[field_position].print_field_with_policy(screen,max_move)

    

    def print_policy_table(self,screen, game_map):
        table_line_dict = {
            "horizontal" : [(40,320), (248,320)],
            "vertical" : [(80,290), (80,720)],
        }

        for line, start_end in table_line_dict.items():
            pygame.draw.line(screen,color=(100,100,100),start_pos=start_end[0], end_pos=start_end[1],width=2)

        for i in range(1,5):
            position_x = (80 + i*42)
            if i % 4 == 0:
                pygame.draw.line(screen,color=(100,100,100),start_pos=(position_x,290), end_pos=(position_x,720),width=2)
            else:
                pygame.draw.line(screen,color=(100,100,100),start_pos=(position_x,300), end_pos=(position_x,720),width=1)

        for i in range(1,26):
            position_y = (320 + i*16)
            if i % 5 == 0:
                pygame.draw.line(screen,color=(100,100,100),start_pos=(40,position_y), end_pos=(248,position_y),width=2)
            else:
                pygame.draw.line(screen,color=(100,100,100),start_pos=(40,position_y), end_pos=(248,position_y),width=1)


        color = (100,100,100)
        font = pygame.font.Font("freesansbold.ttf",11)
        position_x = 86
        position_y = 324
        start_x = position_x
        field_position_x = position_x - 37
        field_position_y = position_y
        for x in range(0,5):
            for y in range(0,5):
                field_position = (x,y)
                value = font.render(str(field_position),True,color)
                screen.blit(value,(field_position_x,field_position_y))

                q_dict = self.q_field_dict[game_map.get_reward_vector()][field_position]
                for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
                    value = q_dict[action]
                    if np.abs(value) > 999:
                        value = round(value)
                    elif np.abs(value) > 99:
                        value = round(value,1)
                    elif np.abs(value) > 9:
                        value = round(value,2)
                    else:
                        value = round(value,3)
                    value = font.render(str(value),True,color)
                    screen.blit(value,(position_x,position_y))
                    position_x = position_x + 42
                
                position_x = start_x
                position_y = position_y + 16
                field_position_y = field_position_y + 16


        action_x = 85
        action_y = 305

        for action in [Move.UP, Move.LEFT, Move.RIGHT,Move.DOWN]:
            value = action.name
            if value == "UP":
                value = font.render("  " + value,True,color)
            else:
                value = font.render(value,True,color)
            screen.blit(value,(action_x,action_y))
            action_x = action_x + 42


        font = pygame.font.Font("freesansbold.ttf",16)
        value = font.render(str(game_map.get_reward_vector()),True,color)
        screen.blit(value,(370,220))


        if self.field_dict:

            table_line_dict = {
                "horizontal" : [(340,320), (422,320)],
                "vertical" : [(380,290), (380,720)],
            }

            for line, start_end in table_line_dict.items():
                pygame.draw.line(screen,color=(100,100,100),start_pos=start_end[0], end_pos=start_end[1],width=2)

            
            position_x = (380 + 42)
            pygame.draw.line(screen,color=(100,100,100),start_pos=(position_x,290), end_pos=(position_x,720),width=2)
            

            for i in range(1,26):
                position_y = (320 + i*16)
                if i % 5 == 0:
                    pygame.draw.line(screen,color=(100,100,100),start_pos=(340,position_y), end_pos=(422,position_y),width=2)
                else:
                    pygame.draw.line(screen,color=(100,100,100),start_pos=(340,position_y), end_pos=(422,position_y),width=1)
            
            color = (100,100,100)
            font = pygame.font.Font("freesansbold.ttf",11)
            position_x = 386
            position_y = 324
            field_position_x = position_x - 37
            field_position_y = position_y
            for x in range(0,5):
                for y in range(0,5):
                    field_position = (x,y)
                    value = font.render(str(field_position),True,color)
                    screen.blit(value,(field_position_x,field_position_y))

                    value = self.field_dict[game_map.get_reward_vector()][field_position]
            
                    if np.abs(value) > 999:
                        value = round(value)
                    elif np.abs(value) > 99:
                        value = round(value,1)
                    elif np.abs(value) > 9:
                        value = round(value,2)
                    else:
                        value = round(value,3)
                    value = font.render(str(value),True,color)
                    screen.blit(value,(position_x,position_y))
                    
                    position_y = position_y + 16
                    field_position_y = field_position_y + 16

            value_x = 386
            value_y = 305
            value = font.render("value",True,color)
            screen.blit(value,(value_x,value_y))

    def print_state(self,screen,game_map):
        color = (100,100,100)
        screen.blit(playerimg,(920,300))
        font = pygame.font.Font("freesansbold.ttf",32)
        value = font.render(str(self.position),True,color)
        screen.blit(value,(970,300))

        field_sort_images = {
            FieldSort.GRASS : grassimg,
            FieldSort.ICE: iceroadimg,
            FieldSort.SUMPF: sumpfimg,
            FieldSort.BAHN: bahnimg,
            FieldSort.END: endcastleimg 
        }

        icon_x = 980
        icon_y = 450
        screen.blit(field_sort_images[game_map.field_dict[self.position].field_sort],(icon_x, icon_y))


        screen.blit(lefticon,(icon_x-33, icon_y))
        screen.blit(upicon,(icon_x, icon_y-33))
        screen.blit(righticon,(icon_x+33, icon_y))
        screen.blit(downicon,(icon_x, icon_y+33))


        actions = {
            Move.UP : (icon_x-10,icon_y-50),
            Move.LEFT : (icon_x-80,icon_y+10),
            Move.RIGHT : (icon_x+70,icon_y+10),
            Move.DOWN : (icon_x-10,icon_y+70),
        }

        font = pygame.font.Font("freesansbold.ttf",16)
        for action,position in actions.items():
            max_value = self.q_field_dict[game_map.get_reward_vector()][self.position][action]
        
            if np.abs(max_value) > 999:
                max_value = round(max_value)
            elif np.abs(max_value) > 99:
                max_value = round(max_value,1)
            elif np.abs(max_value) > 9:
                max_value = round(max_value,2)
            else:
                max_value = round(max_value,3)
            value = font.render(str(max_value),True,color)
            screen.blit(value,position)
    

        max_value = float("-inf")
        max_move = Move.DOWN
        for move,value in self.q_field_dict[game_map.get_reward_vector()][self.position].items():
            if value > max_value:
                max_move = move
                max_value = value

        field_policy = {
                Move.UP : upicon,
                Move.DOWN: downicon,
                Move.LEFT: lefticon,
                Move.RIGHT: righticon
            }
        if np.abs(max_value) > 999:
            max_value = round(max_value)
        elif np.abs(max_value) > 99:
            max_value = round(max_value,1)
        elif np.abs(max_value) > 9:
            max_value = round(max_value,2)
        else:
            max_value = round(max_value,3)
        font = pygame.font.Font("freesansbold.ttf",32)
        value = font.render(str(max_value),True,color)
        screen.blit(value,((920 + 50,icon_y+150)))
        screen.blit(field_policy[max_move], (920,icon_y+150))

    def print_optimal_score(self, screen):
        color = (100,100,100)
        font = pygame.font.Font("freesansbold.ttf",32)
        score = font.render("Optima V: " + str(round(self.value_function_evaluate[(1,1,1,1,1)][(0,0)],3)),True,color)
        screen.blit(score,(810,170))
        score = font.render("Optima Q: " + str(round(self.q_function_evaluate[(1,1,1,1,1)][(0,0)],3)),True,color)
        screen.blit(score,(810,210))

def from_string_to_tuple(tuple_string):
    return tuple([int(re.findall(r'\d+', element)[0]) for element in tuple_string.split(",")])

def getAgent(map_size, reward_vector, transfer_agent):
    if transfer_agent:
        return TransferAgent(map_size,reward_vector)
    else:  
        return VAgent(map_size,reward_vector)
