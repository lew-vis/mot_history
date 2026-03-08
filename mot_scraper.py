import requests
import string
import time
import csv

# -------------------------
# CONFIGURATION
# -------------------------

TENANT_ID = ""
CLIENT_ID = ""
CLIENT_SECRET = ""
API_KEY = ""


TOKEN_URL = f"https://login.microsoftonline.com/{TENANT_ID}/oauth2/v2.0/token"
SCOPE = "https://tapi.dvsa.gov.uk/.default"
BASE_URL = "https://history.mot.api.gov.uk/v1/trade/vehicles/registration/{}"


# -------------------------
# GET ACCESS TOKEN
# -------------------------

def get_access_token():
    payload = {
        "grant_type": "client_credentials",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "scope": SCOPE
    }

    headers = {
        "Content-Type": "application/x-www-form-urlencoded"
    }

    response = requests.post(TOKEN_URL, data=payload, headers=headers)
    response.raise_for_status()
    return response.json()["access_token"]

# -------------------------
# MAIN
# -------------------------

def main():
    token = get_access_token()

    headers = {
        "Accept": "application/json",
        "Authorization": f"Bearer {token}",
        "X-API-Key": API_KEY
    }

    first_letter_variants = ["H"] # EG H
    suffix_base = "VW" # EG VW
    year_variants = ["19"] # EG 19
    last_letter_variants = [ "O"] # EG L

    results = []

    for first_letter in first_letter_variants:
        for second_letter in string.ascii_uppercase:
            for year in year_variants:
                for last_letter in last_letter_variants:

                    registration = f"{first_letter}{second_letter}{year}{suffix_base}{last_letter}"

                    response = requests.get(
                        BASE_URL.format(registration),
                        headers=headers
                    )

                    if response.status_code == 200:
                        vehicle = response.json()

                        make = vehicle.get("make")
                        model = vehicle.get("model")
                        colour = vehicle.get("primaryColour")

                        # Extract most recent test location (if available)
                        test_location = None
                        mot_tests = vehicle.get("motTests", [])

                        for test in mot_tests:
                            if "location" in test and test["location"]:
                                test_location = test["location"]
                                break  # stop at first found

                        results.append({
                            "registration": registration,
                            "make": make,
                            "model": model,
                            "colour": colour,
                            "test_location": test_location
                        })

                    elif response.status_code != 404:
                        print(f"{registration} -> Error {response.status_code}")

                    time.sleep(0.3)

    # -------------------------
    # EXPORT CSV
    # -------------------------

    with open("vehicle_results.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["registration", "make", "model", "colour", "test_location"]
        )
        writer.writeheader()
        writer.writerows(results)

    print(f"Exported {len(results)} records to vehicle_results.csv")


if __name__ == "__main__":
    main()