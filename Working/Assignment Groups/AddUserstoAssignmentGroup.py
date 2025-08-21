import time
import csv
import requests
from requests.auth import HTTPBasicAuth
from datetime import datetime, timedelta, date
import os

from dotenv import load_dotenv

load_dotenv()   # this loads values from .env into environment variables

# Set the API endpoint and Headers
Directory = os.getcwd()
# Comment out the next line and uncomment the second line if you'd like to use environment varibles instead of manually typing the server URL
InputURL = input("Server Number (If your Server is CN123 then input 123):\n")
# InputURL = os.getenv("API_URL_PROD")
api_url = 'https://as' + InputURL + '.awmdm.com/api'
api_username = os.getenv("API_USERNAME_PROD")
api_password = os.getenv("API_PASSWORD_PROD")
api_key = os.getenv("API_KEY_PROD")
Headers = {'Accept': 'application/json', 'aw-tenant-code': api_key}
api_auth = HTTPBasicAuth(api_username, api_password)
query_params = {'page': 0, 'page_size': 100}
AssigmentGroup = "123456"  # Application
url = f'{api_url}/mdm/smartgroups/{AssigmentGroup}'
Today = str(date.today())
Path = "Exports/" + Today + "-" + "CN" + InputURL + "(Prod)"
print(url)

# Create Directory
isExist = os.path.exists(Path)
if not isExist:
    os.makedirs(Path)


def send_user(user, url, Headers):
    """Send a single user's data to the API."""
    payload = {
        "Name": "Application Group - Application Comms",
        "CriteriaType": "UserDevice",
        "ManagedByOrganizationGroupId": "56789",  # Top level Organization Group ID
        "UserAdditions": [{
            "Id": user['Id'],
            "Name": user['Name']
        }]
    }
    response = requests.put(url, headers=Headers, auth=api_auth, json=payload)
    print("Response:", response.text)  # More detailed response logging
    return response


def process_users(filename, url, Headers):
    """Read users from a CSV file and send them to the API one by one."""
    with open(filename, mode='r', newline='', encoding='utf-8-sig') as file:
        reader = csv.DictReader(file)
        for user in reader:
            print("Processing user:", user)  # Debugging line
            response = send_user(user, url, Headers)
            print(
                f'Sending {user["Name"]} response: {response.status_code} - {response.text}')


# CSV file path
filename = Path + '/' + AssigmentGroup + '.csv'
print(filename)

# Process each user from the CSV file
process_users(filename, url, Headers)

# CSV file path
filename = Path + '/' + AssigmentGroup + '.csv'

# Process each user from the CSV file
process_users(filename, url, Headers)
