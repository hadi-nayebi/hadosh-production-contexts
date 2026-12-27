import sys; sys.path.insert(0,'work/u4-gen-c1-2')
import numpy as np
from search_fast import prep, ramp
from search_batch import batch, ramp_seg
pre=prep('Rim | houseboat')
print('zero ramp18',batch(pre,[(0,0,0)],ramp))
print('zero seg',batch(pre,[(0,0,0)],ramp_seg))
print('up seg',batch(pre,[(0,0,0.3),(0,0.3,0),(0,-0.3,0),(-0.3,0,0),(0.3,0,0)],ramp_seg))
