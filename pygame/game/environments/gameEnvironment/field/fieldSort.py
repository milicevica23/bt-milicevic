from enum import Enum
import numpy as np

class FieldSort(Enum):
    GRASS = 0
    #CUSTOM = 0
    WALL = 1
    END = 100
    ICE = 0

    @classmethod
    def takeRandomField(cls):
        return np.random.choice([FieldSort.GRASS, FieldSort.ICE], p=[0.9, 0.1])