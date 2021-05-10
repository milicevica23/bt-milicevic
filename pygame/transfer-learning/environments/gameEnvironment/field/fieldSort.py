from enum import Enum
import numpy as np

class FieldSort(Enum):
    BAHN = (0.9,0.05,0.05)
    #BAHN = (1,0,0)
    GRASS = (0.8,0.1,0.1)
    SUMPF = (0.6,0.2,0.2)
    ICE = (0.4,0.3,0.3)
    WALL = 1
    END = (1,1,1)

    @classmethod
    def takeRandomField(cls):
        return np.random.choice([FieldSort.GRASS, FieldSort.BAHN,FieldSort.ICE,FieldSort.SUMPF], p = [0.25,0.25,0.25,0.25])