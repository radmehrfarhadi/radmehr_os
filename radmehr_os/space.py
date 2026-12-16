import requests
import webbrowser
from bs4 import BeautifulSoup


def Space():

    while True:
        print("\n--- NASA Space Menu ---")
        print("1. Astronomy picture")
        print("2. Exit")
        print("3. ISS location")

        try:
            choice = int(input("Choose: "))

        except ValueError:
            print("Please enter a valid number.")
            continue


        if choice == 1:
            nasa_date = input(
                "What day? (Format: YYMMDD, example: 260731): "
            )

            url = f"https://science.nasa.gov/wp-json/wp/v2/apod-basic/{nasa_date}"

            try:
                response = requests.get(url, timeout=15)
                data = response.json()

                if response.status_code == 200:
                    webbrowser.open(data["url"])

                    print("\nTitle:")
                    print(data["title"])

                    print("\nURL:")
                    print(data["url"])

                    print("\nExplanation:")
                    print(BeautifulSoup(data["explanation"], "html.parser").get_text())

                else:
                    print("NASA Error:")
                    print(data.get("msg"))

            except Exception as e:
                print("NASA request failed")



        elif choice == 3:
            url2 = "https://api.wheretheiss.at/v1/satellites/25544"

            try:
                response = requests.get(url2, timeout=15)
                response.raise_for_status()
                data = response.json()

                lat = data["latitude"]
                lon = data["longitude"]

                print("\nISS Location:")
                print("Latitude:", lat)
                print("Longitude:", lon)

                google_maps_url = (
                    f"https://www.google.com/maps?q={lat},{lon}"
                )

                webbrowser.open(google_maps_url)

            except Exception as e:
                print("ISS API error:", e)



        elif choice == 2:
            print("Exit Space module...")
            break


        else:
            print("Invalid choice!")