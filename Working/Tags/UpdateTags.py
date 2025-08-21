import csv
import requests
from requests.auth import HTTPBasicAuth
from datetime import datetime, timedelta, date
import os

from dotenv import load_dotenv

load_dotenv()   # this loads values from .env into environment variables

# Set the API endpoint and headers
api_username = os.getenv("API_USERNAME_PROD")
api_password = os.getenv("API_PASSWORD_PROD")
api_key = os.getenv("API_KEY_PROD")
Directory = os.getcwd()
# Comment out the next line and uncomment the second line if you'd like to use environment varibles instead of manually typing the server URL
InputURL = input("Server Number (If your Server is CN123 then input 123):\n")
# InputURL = os.getenv("API_URL_PROD")
api_url = 'https://as' + InputURL + '.awmdm.com/api'
Headers = {'Accept': 'application/json', 'aw-tenant-code': api_key}
api_auth = HTTPBasicAuth(api_username, api_password)
# query_params = {'page': 0, 'page_size': 1}
url = f'{api_url}/system/groups/56789/tags'
Today = str(date.today())
Path = "Exports/" + Today + "-" + "CN" + InputURL + "(Prod)"

# Create Directory
os.makedirs(Path, exist_ok=True)

devices_to_delete = []
output_rows = []

# Start a session
with requests.Session() as session:
    session.auth = api_auth
    session.headers = Headers

    # Read the CSV file containing the Id numbers
    with open(Path + '/FlaggedForTagChange' + '.csv', 'r') as file:
        reader = csv.reader(file)
        # Skip the header row
        next(reader)
        for row in reader:
            Id = row[0]  # number of columns in the csv 0-X 0=Id
            TagName = row[1]
            TagType = row[2]
            LocationGroupId = row[3]
            NeedsUpdated = row[4]
            # Build the API request URL to get the device details
            tagurl = f'{url}/{Id}/update'

            tag_payload = {
                # "Id": Id,
                # "TagAvatar": TagName,
                "TagName": NeedsUpdated,
                # "TagType": TagType,
                # "LocationGroupId": LocationGroupId
            }

            # response = session.get(baseurl)
            response = session.post(tagurl, json=tag_payload)
            print(response)
            print(response.text)

            output_rows.append(
                [Id, TagName, TagType, LocationGroupId, NeedsUpdated, response.status_code])

# Write to the CSV after the loop
with open(Path + '/FlaggedTagChangeResults' + '(Prod)' + '.csv', 'w', newline='') as output_file:
    writer = csv.writer(output_file)
    writer.writerows(output_rows)
