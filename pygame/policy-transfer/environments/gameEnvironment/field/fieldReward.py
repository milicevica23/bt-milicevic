from enum import Enum
import numpy as np

class FieldReward(Enum):

    DIAMANT = 2
    FIRE = -2
    NONE = -0.125
    WIN = 4

    @classmethod
    def takeRandomField(cls):
        return np.random.choice([FieldReward.DIAMANT,FieldReward.FIRE,FieldReward.NONE], p=[0.1,0.1,0.8])