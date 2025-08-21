import csv
import requests
from requests.auth import HTTPBasicAuth
from datetime import datetime, timedelta, date
import os

from dotenv import load_dotenv

load_dotenv()   # this loads values from .env into environment variables


# Variables for the Workspace ONE UEM API endpoint and credentials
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
Today = str(date.today())
Path = "Exports/" + Today + "-" + "CN" + InputURL + '(Prod)'

# Create Directory
isExist = os.path.exists(Path)
if not isExist:
    os.makedirs(Path)


# Read the CSV file containing the Udid numbers
with open(Path + '/Devices' + '(Prod)' + InputURL + '.csv', 'r') as file:
    reader = csv.reader(file)
    # Skip the header row
    next(reader)
    # Iterate through the rows of the CSV file
    #     url = f'{api_url}/mdm/devices/?Searchby=UdidNumber&id={Udid}'
    # # Send the DELETE request to the API
    # response = requests.delete(url, headers=Headers, auth=api_auth)
    for row in reader:
        Udid = row[3]  # number of columns in the csv 0-X 3=Udid
        # Build the API request URL to get the device details
        url = f'{api_url}/mdm/devices/?Searchby=Udid&id={Udid}'
        response = requests.get(url, headers=Headers, auth=api_auth)
        # print(response.text)
        if response.status_code == 200:
            # Parse the response JSON
            device = response.json()
            # Get the last check-in time of the device
            last_checkin = datetime.strptime(
                device['LastSeen'], '%Y-%m-%dT%H:%M:%S.%f')
            # Calculate the time difference between now and the last check-in time
            time_difference = datetime.utcnow() - last_checkin
            if time_difference > timedelta(days=60):
                # Send the DELETE request to the API
                response = requests.delete(url, headers=Headers, auth=api_auth)
                with open(Path + '/DeleteResults' + '(Prod)' + '.csv', 'a', newline='') as output_file:
                    writer = csv.writer(output_file)
                    writer.writerow([Udid, response.status_code, "Deleted"])
                    # print(f'Deleting device with Udid {Udid} that haven\'t checked in for 60 days: {response.status_code}', file='Exports/deleted' + Today + '-' + api_url[10:13]+ '(Prod)')
            else:
                with open(Path + '/DeleteResults' + '(Prod)' + '.csv', 'a', newline='') as output_file:
                    writer = csv.writer(output_file)
                    writer.writerow([Udid, "N/A", "Not Deleted, checked-in"])
                    # print(f'Device with Udid {Udid} checked-in recently, it will not be deleted.', file=CheckedinFiles)
        else:
            with open(Path + '/DeleteResults' + '(Prod)' + '.csv', 'a', newline='') as output_file:
                writer = csv.writer(output_file)
                writer.writerow([Udid, response.status_code, "NotFound"])
                # print(f'Device with Udid {Udid} not found, skipping', file='Exports/NotFound' + Today + '-' + api_url[10:13]+ '(Prod)')
