import csv
import requests
from requests.auth import HTTPBasicAuth
from datetime import datetime, timedelta, date
import os

from dotenv import load_dotenv

load_dotenv()   # this loads values from .env into environment variables

# Set the API endpoint and headers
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
url = f'{api_url}/mdm/devices/search'
Today = str(date.today())
Path = "Exports/" + Today + "-" + "CN" + InputURL + "(Prod)"

# Create Directory
isExist = os.path.exists(Path)
if not isExist:
    os.makedirs(Path)

# Make the API call to get the list of devices
# response = requests.get(url, headers=Headers, auth=api_auth, params=query_params)
# print(response.json)
# devices = response.json()["Devices"]

# Create a CSV file with the required columns
with open(Path + '/Devices' + '(Prod)' + InputURL + '.csv', mode='w') as csv_file:
    fieldnames = ['Username', 'LastSeen', 'IMEI', 'UDID', 'Platform', 'Model',
                  'SerialNumber', 'PhoneNumber', 'Ownership', 'UserEmailAddress', 'UserName']
    writer = csv.DictWriter(
        csv_file, fieldnames=fieldnames, lineterminator='\r')
    writer.writeheader()
    while True:
        response = requests.get(url, headers=Headers,
                                auth=api_auth, params=query_params)
        # print(response)
        try:
            devices = response.json()['Devices']
        except:
            print("No data returned by API")
            break

        for device in devices:
            # Write the device information to the CSV file
            writer.writerow({
                'Username': device["UserName"],
                'LastSeen': device["LastSeen"],
                'IMEI': device["Imei"],
                'UDID': device["Udid"],
                'Platform': device["Platform"],
                'Model': device["Model"],
                'SerialNumber': device["SerialNumber"],
                'PhoneNumber': device["PhoneNumber"],
                'Ownership': device["Ownership"],
                'UserEmailAddress': device["UserEmailAddress"],
                'UserName': device["UserName"]
            })

        if len(devices) < query_params['page_size']:
            break
        query_params['page'] += 1
