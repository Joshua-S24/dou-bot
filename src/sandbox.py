import csv

# empty fields are represented as '' (empty string)
new_dict : dict = {}
with open('sample.csv', newline='') as csvfile:
    reader = csv.DictReader(csvfile)
    for row in reader:
        print(row['Words'], row['Weight'])
        new_dict[row['Words']] = row['Weight']
print(new_dict)