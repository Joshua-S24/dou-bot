# proof-of-concept (v1)
import csv
import re

SCORE_THRESHOLD : int = 100

def scan_text(text : str) -> bool:
    """Returns True if text contains too many flagged words."""
    print(f"Input: {text}")
    score : int = 0
    index : dict = {}
    with open('src/sample.csv', newline='') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            #print(row['Words'], row['Weight'])
            index[row['Words']] = int(row['Weight'])
    #print(new_dict)
    for word in re.findall(r"[\w@\b]+", text):
        word = word.lower()
        print(word)
        #TODO: Check words individually using a for loop rather than the whole index to protect against typos
        if word in index: 
            score += index[word]
    print(f"Score: {score}")
    if score < SCORE_THRESHOLD:
        return False
    else:
        return True

if __name__ == "__main__":
    test = "dmme"
    scan_text(test)