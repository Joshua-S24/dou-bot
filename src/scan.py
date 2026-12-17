# proof-of-concept (v1)
import csv
import re

SCORE_THRESHOLD : int = 100
index : dict = {}

def refresh_index() -> None:
    with open('src/flag_words.csv', newline='') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            #print(row['Words'], row['Weight'])
            index[row['Words']] = int(row['Weight'])

def scan_text(text : str) -> tuple[bool, int]:
    """Returns True if text contains too many flagged words. (Based on SCORE_THRESHOLD.)"""
    print(f"Input:\n{text}")
    score : int = 0
    
    found_words = []
    refresh_index()
    #print(new_dict)
    for word in re.findall(r"[\w@\b]+", text): #regex includes '@' to catch '@everyone'
        word = word.lower()
        for flagged_word in index: # individual for loop for each flagged word to catch typos like 'dmme'
            if flagged_word in word:
                score += index[flagged_word]
                found_words.append(flagged_word)
    #print(f"Index: {index}")
    print(f"Score: {score}")
    print(f"Found words: {found_words}")
    if score < SCORE_THRESHOLD:
        return False, score
    else:
        return True, score

if __name__ == "__main__":
    test = "dmme dmme @everyone \n hi"
    scan_text(test)