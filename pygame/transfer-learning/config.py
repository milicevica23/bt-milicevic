import os
BASE_PATH= "C:/Users/amilicev/Desktop/Bachelor/git/BT_Milicevic/pygame/transfer-learning"
EXPERIMENT_NAME = "experiment3"
MAP_REWARD_NAME = "dict_field_rewards_5x5.json"
MAP_FIELD = "dict_field_sort_5x5.json" 
FIELD_DYNAMIC = "dynamics.json" 

USE_DYNAMIC = True
USE_HOMOGEN_DYNAMIC = True

AGENT_Q_VALUES = ["ICE433_agent","GRASS811_agent","SUMPF622_agent","BAHN955_agent"]
#AGENT_Q_VALUES = ["SUMPF622_agent"]

EXPERIMENT_PATH = BASE_PATH + "/experiments" + "/" + EXPERIMENT_NAME
MAP_REWARD_PATH = EXPERIMENT_PATH + "/map_data" + "/" + MAP_REWARD_NAME
DYNAMIC_PATH = EXPERIMENT_PATH + "/map_data" + "/" + FIELD_DYNAMIC
MAP_FIELD_PATH = EXPERIMENT_PATH + "/map_data" + "/" + MAP_FIELD
EXPERIMENT_RESULT_PATH = EXPERIMENT_PATH + "/results" + "/" 


AGENT_PATH = EXPERIMENT_PATH + "/agent_data/"

ICONS_PATH = BASE_PATH + "/environments/icons"


print("BASE_PATH: ", BASE_PATH)
print("EXPERIMENT_PATH: ", EXPERIMENT_PATH)
print("MAP_REWARD_PATH: ", MAP_REWARD_PATH)
print("MAP_FIELD_PATH: ", MAP_FIELD_PATH)
print("DYNAMIC_PATH: ", DYNAMIC_PATH)
print("EXPERIMENT_RESULT_PATH: ", EXPERIMENT_RESULT_PATH)
print("AGENT_PATH: ", AGENT_PATH)
print("ICONS_PATH: ", ICONS_PATH)