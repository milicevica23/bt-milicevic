from enum import Enum
import numpy as np

class FieldSort(Enum):
    # BAHN = (1,0,0)
    # GRASS = (0.8,0.1,0.1)
    # SUMPF = (0.6,0.2,0.2)
    # ICE = (0.4,0.3,0.3)

    
    BAHN = (1,0,0)
    GRASS = (0.8,0.1,0.1)
    SUMPF = (0.6,0.2,0.2)
    ICE = (0.4,0.3,0.3)
    WALL = 1
    END = 100

    @classmethod
    def takeRandomField(cls):
        return np.random.choice([FieldSort.GRASS, FieldSort.BAHN,FieldSort.ICE,FieldSort.SUMPF], p = [0.4,0.3,0.1,0.2])