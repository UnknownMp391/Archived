import random
from . import config

daily_sentence_set=[]
print("Start loading daily sentence...")
with open(config.DATA_DAILY_SENTENCE) as f:
    for i in f.readlines():
        j=i.strip()
        if j and j not in daily_sentence_set:
            daily_sentence_set.append(j)
print("Loaded %i sentences."%len(daily_sentence_set))

def daily_sentence_get():
    return random.choice(daily_sentence_set)

