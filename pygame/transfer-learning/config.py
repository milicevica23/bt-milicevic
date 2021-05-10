import os
BASE_PATH= "C:/Users/amilicev/Desktop/Bachelor/git/BT_Milicevic/pygame/transfer-learning"
EXPERIMENT_NAME = "experiment1"
MAP_REWARD_NAME = "dict_field_rewards_5x5.json"
MAP_FIELD = "dict_field_sort_5x5.json" 

AGENT_Q_VALUES = ["SUMPF_agent1","ICE_agent1"]#,"GRASS_agent1","BAHN_agent1"]#,]#,

EXPERIMENT_PATH = BASE_PATH + "/experiments" + "/" + EXPERIMENT_NAME
MAP_REWARD_PATH = EXPERIMENT_PATH + "/map_data" + "/" + MAP_REWARD_NAME
MAP_FIELD_PATH = EXPERIMENT_PATH + "/map_data" + "/" + MAP_FIELD

AGENT_PATH = EXPERIMENT_PATH + "/agent_data/"

ICONS_PATH = BASE_PATH + "/environments/icons"


print("BASE_PATH: ", BASE_PATH)
print("EXPERIMENT_PATH: ", EXPERIMENT_PATH)
print("MAP_REWARD_PATH: ", MAP_REWARD_PATH)
print("MAP_FIELD_PATH: ", MAP_FIELD_PATH)
print("AGENT_PATH: ", AGENT_PATH)
print("ICONS_PATH: ", ICONS_PATH)