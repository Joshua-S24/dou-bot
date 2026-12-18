# proof-of-concept (v1)
import csv
import re

SCORE_THRESHOLD : int = 100
index : dict = {}
word_file : str = 'src/flag_words.csv'

def refresh_index() -> None:
    with open(word_file, newline='') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            #print(row['Words'], row['Weight'])
            index[row['Words']] = int(row['Weight'])

def append_index(new_word : str, input : int) -> None:
    with open(word_file, 'a') as f:
        writer = csv.writer(f)
        writer.writerow([new_word, input])

def scan_text(text : str, threshold : int = SCORE_THRESHOLD) -> tuple[bool, int]:
    """Returns True if text contains too many flagged words."""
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
    if score < threshold:
        return False, score
    else:
        return True, score

if __name__ == "__main__":
    test = "dmme dmme @everyone \n hi"
    scan_text(test, 200)
    append_index("moo", 10)