import requests
import argparse
import sys
from colorama import init, Fore, Style
import ascii_magic
from io import BytesIO

init(autoreset=True)

def funfact():
    """Learn a new fun fact"""
    try:
        req = requests.get("https://uselessfacts.jsph.pl/api/v2/facts/random")
        if req.status_code == 200:
            print(f"\n Random fact: {Style.BRIGHT}{req.json()['text']}\n")
        else:
            raise Exception
    except:
        print("It seems that your internet is not woring")
        print(f"So here's a fact: Did you know that {Style.BRIGHT}Australia is wider than the moon?")

def get_data(ctrname):
    """Get data on a country"""
    url = f"https://restcountries.com/v3.1/name/{ctrname}?fullText=true"
    response = requests.get(url)
    if response.status_code != 200:
        print(f"Oh no! Something went wrong. Check if {ctrname} exists.")
        print("To say sorry, here is a random fact")
        funfact()
        sys.exit(1)
    
    raw_data = response.json()
    
    # Fix: API returns a list [ {...} ], so we take the first item
    if isinstance(raw_data, list) and len(raw_data) > 0:
        return raw_data[0]
    return raw_data

def main():
    parser = argparse.ArgumentParser(description="Global Nomad")
    subparsers = parser.add_subparsers(dest="command", required=True)

    #subcommand 1
    scout_parser = subparsers.add_parser("scout", help="Get information on a country")
    scout_parser.add_argument("country", type=str, help="The country to investigate")
    #for those people who use miles for some reason
    scout_parser.add_argument("--imperial", action="store_true", help="Use miles")

    compare_parser = subparsers.add_parser("compare", help="Compare two countries")
    compare_parser.add_argument("country_a", type=str, help="First country")
    compare_parser.add_argument("country_b", type=str, help="Second country")

    # the random api for bored people (and if the site doesnt load :C )
    subparsers.add_parser("fact", help="Get a random fact because why not")

    #flag
    flag_parser = subparsers.add_parser("flag", help="Get a flag on a country with 2 letter code")
    flag_parser.add_argument("code", type=str, help="2 letter country code")

    args = parser.parse_args()

    if args.command == "scout":
        data = get_data(args.country)
        name = data['name']['common']
        capital = data.get('capital', ['N/A'])
        pop = data.get('population', 0)
        area = data.get('area', 0)
        currency_code = list(data.get('currencies', {}).keys())

        #print the thingies
        print(f"\n REPORT: {name.upper()}")
        print(f'Capital: {capital}')
        print(f'Population: {pop:,}')
        print(f'Currency: {currency_code}')

        if args.imperial: # ̶s̶c̶r̶e̶w̶ ̶y̶o̶u̶
            miles = area * 0.386102 # bruh who uses this
            print(f'Size: {miles:,.2f} sq miles')
        else: #since yk... metric should be default
            #unless they specifically select the inferior measurement
            print(f'Size: {area:,} sq km')
        print('-' * 30 + '\n')

    elif args.command == 'compare':
        data_a = get_data(args.country_a)
        data_b = get_data(args.country_b)

        pop_a = data_a['population']
        pop_b = data_b['population']
        popdiff = abs(pop_a - pop_b) #but what if b is more than a

        winner = data_a['name']['common'] if pop_a > pop_b else data_b['name']['common']

        print(f"\n{winner} is larger by {popdiff:,} people.")

    elif args.command == 'fact':
        funfact()

    elif args.command == 'flag':
        code = args.code.upper()
        img_url = f"https://flagsapi.com/{code}/flat/64.png"
        
        try:
            response = requests.get(img_url)
            img_file = BytesIO(response.content)
            
            output = ascii_magic.from_image(img_file)
            output.to_terminal(columns=60)
            print(f"\n{Style.BRIGHT}Flag of {code}")
        except Exception as e:
            print(f"Could not render image: {e}")
            print(f"View it here: {img_url}")

if __name__ == "__main__":
    main()