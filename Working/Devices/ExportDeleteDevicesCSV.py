import csv
import requests
from requests.auth import HTTPBasicAuth
from datetime import datetime, timedelta, date, timezone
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
Path = "Exports/" + Today + "-" + "CN" + InputURL + "(Prod)"

# Create Directory
os.makedirs(Path, exist_ok=True)

devices_to_delete = []
output_rows = []

# Start a session
with requests.Session() as session:
    session.auth = api_auth
    session.headers = Headers

    # Read the CSV file containing the Udid numbers
    with open(Path + '/Devices' + '(Prod)1234' + '.csv', 'r') as file:
        reader = csv.reader(file)
        # Skip the header row
        next(reader)
        for row in reader:
            Udid = row[3]  # number of columns in the csv 0-X 3=Udid
            IMEI = row[2]
            Username = row[0]
            LastSeen = row[1]
            Platform = row[4]
            SerialNumber = row[6]
            Model = row[5]
            PhoneNumber = row[7]
            Ownership = row[8]
            UserEmail = row[9]
            # Build the API request URL to get the device details
            url = f'{api_url}/mdm/devices/?Searchby=Udid&id={Udid}'
            response = session.get(url)

            if response.status_code == 200:
                # Parse the response JSON
                device = response.json()
                # Get the last check-in time of the device

                last_checkin = datetime.strptime(
                    device['LastSeen'], '%Y-%m-%dT%H:%M:%S.%f')
                # Calculate the time difference between now and the last check-in time
                last_checkin = last_checkin.replace(tzinfo=timezone.utc)
                time_difference = datetime.now(timezone.utc) - last_checkin
                if time_difference > timedelta(days=60):
                    devices_to_delete.append(
                        [Username, LastSeen, IMEI, Udid, Platform, SerialNumber, Ownership, UserEmail])
                    print(f'{Udid}TD')
                else:
                    output_rows.append(
                        [IMEI, Udid, "N/A", "Not Deleted, checked-in"])
                    print(f'{Udid}CI')
            else:
                output_rows.append(
                    [IMEI, Udid, response.status_code, "NotFound"])
                print(f'{Udid}NF')

# Write the devices that would be deleted to a CSV file
with open(Path + '/DevicesToBeDeleted' + '(Prod)' + '.csv', 'w', newline='') as output_file:
    writer = csv.writer(output_file)
    writer.writerow(['Username', 'LastSeen', 'IMEI', 'Udid',
                    'Platform', 'SerialNumber', 'Ownership', 'UserEmail'])
    writer.writerows(devices_to_delete)

# Write the output rows to the DeleteResults CSV
with open(Path + '/DeleteResults' + '(Prod)' + '.csv', 'w', newline='') as output_file:
    writer = csv.writer(output_file)
    writer.writerows(output_rows)
