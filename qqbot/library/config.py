import os
from os.path import join as path_join

BASE_DIR = os.path.dirname(__file__)

DATA_DIR = path_join(BASE_DIR,'data')

DATA_DAILY_SENTENCE = path_join(DATA_DIR,'daily-sentence.txt')

LYRICS_DATA = path_join(DATA_DIR,'guess-data')
