import requests
import csv

base_url = "https://pokeapi.co/api/v2/pokemon/"

def get_pokemon_info(name):
  url = f"{base_url}{name}"
  response = requests.get(url)
  if response.status_code == 200:
    pokemondata = response.json()
    pokemon_info = {
      'name': pokemondata['name'],
      'type': pokemondata['types'][0]['type']['name'],
      'hp': pokemondata['stats'][0]['base_stat']
    }
    with open('api-practice/pokemon.csv', 'w') as file:
      csv_writer = csv.DictWriter(file, fieldnames=['name', 'type', 'hp'])
      csv_writer.writeheader()
      csv_writer.writerow(pokemon_info)
    return(pokemondata)

  else:
    print(response.status_code)
    return None

pokemon_name = "charizard"
pokemon_info = get_pokemon_info(pokemon_name)
