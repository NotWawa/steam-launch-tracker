import csv 

with open('api-practice/pokemon.csv', 'w') as file:
    csv_writer = csv.DictWriter(file, fieldnames=['name', 'type', 'hp'])
    csv_writer.writeheader()

