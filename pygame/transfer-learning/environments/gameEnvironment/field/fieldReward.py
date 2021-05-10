from enum import Enum
import numpy as np

class FieldReward(Enum):
    DIAMANT = 1
    FIRE = -4
    NONE = -1000
    WIN = 2

    @classmethod
    def takeRandomField(cls):
        return np.random.choice([FieldReward.DIAMANT,FieldReward.FIRE,FieldReward.NONE], p=[0.1,0.1,0.8])