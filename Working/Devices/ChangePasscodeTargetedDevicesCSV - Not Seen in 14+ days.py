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
Path = "Exports/" + Today + "-" + "CN" + InputURL + "(Prod)"
new_passcode = "DeviceCompliance"
message_body = "This device is out of compliance and must be replaced. Please visit http://mobilityrefresh.CompanyDomain.com/ for more information"

# Create Directory
os.makedirs(Path, exist_ok=True)

devices_to_delete = []
output_rows = []

# Start a session
with requests.Session() as session:
    session.auth = api_auth
    session.headers = Headers

    # Read the CSV file containing the Udid numbers
    with open(Path + '/FlaggedForPasscodeChange' + '.csv', 'r') as file:
        reader = csv.reader(file)
        # Skip the header row
        next(reader)
        for row in reader:
            Udid = row[3]  # number of columns in the csv 0-X 3=Udid
            IMEI = row[2]
            Username = row[0]
            LastSeen = row[1]
            # Build the API request URL to get the device details
            baseurl = f'{api_url}/mdm/devices/?Searchby=Udid&id={Udid}'
            passcodeurl = f'{api_url}/mdm/devices/commands/changepasscode?Searchby=Udid&id={Udid}'
            messageurl = f'{api_url}/mdm/devices/messages/push?Searchby=Udid&id={Udid}'
            passcode_payload = {
                "passcode": new_passcode,
                #    "searchby": "Udid",
                #    "id": Udid
            }
            message_payload = {
                "MessageBody": message_body,
                "Application": "Airwatch",
                "MessageType": "Apns"
            }

            response = session.get(baseurl)

            if response.status_code == 200:
                # Parse the response JSON
                device = response.json()
                # Get the last check-in time of the device
                last_checkin = datetime.strptime(
                    device['LastSeen'], '%Y-%m-%dT%H:%M:%S.%f')
                # Calculate the time difference between now and the last check-in time
                time_difference = datetime.utcnow() - last_checkin
                if time_difference < timedelta(days=14):
                    # Send the DELETE request to the API
                    response = session.post(passcodeurl, json=passcode_payload)
                    output_rows.append(
                        [Username, LastSeen, IMEI, Udid, response.status_code, "Passcode changed"])
                    response = session.post(messageurl, json=message_payload)
                    output_rows.append(
                        [Username, LastSeen, IMEI, Udid, response.status_code, "Message sent"])
                else:
                    output_rows.append(
                        [Username, LastSeen, IMEI, Udid, "N/A", "Passcode not changed, checked-in"])
            else:
                output_rows.append(
                    [Username, LastSeen, IMEI, Udid, response.status_code, "NotFound"])

# Write to the CSV after the loop
with open(Path + '/FlaggedPasscodeResults' + '(Prod)' + '.csv', 'w', newline='') as output_file:
    writer = csv.writer(output_file)
    writer.writerows(output_rows)
