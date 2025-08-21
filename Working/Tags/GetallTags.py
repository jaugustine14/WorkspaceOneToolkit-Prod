import csv
import requests
from requests.auth import HTTPBasicAuth
from datetime import datetime, timedelta, date
import os

from dotenv import load_dotenv

load_dotenv()   # this loads values from .env into environment variables

# Set the API endpoint and headers
api_username = os.getenv("API_USERNAME_PROD")
api_password = r'Password'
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
isExist = os.path.exists(Path)
if not isExist:
    os.makedirs(Path)

# Make the API call to get the list of tags
# response = requests.get(url, headers=Headers, auth=api_auth, params=query_params)
# print(response.json)
# tags = response.json()["Tags"]

# Create a CSV file with the required columns
with open(Path + '/Tags' + '(Prod)' + InputURL + '.csv', mode='w', newline='', encoding='utf-8') as csv_file:
    fieldnames = ['Id', 'TagName', 'TagType', 'LocationGroupId']
    writer = csv.DictWriter(
        csv_file, fieldnames=fieldnames, lineterminator='\r')
    writer.writeheader()
    response = requests.get(url, headers=Headers, auth=api_auth)
    tags = response.json()['Tags']
    for tag in tags:
        # Write the tag information to the CSV file
        writer.writerow({
            'Id': tag["Id"],
            'TagName': tag["TagName"],
            'TagType': tag["TagType"],
            'LocationGroupId': tag["LocationGroupId"]
        })
