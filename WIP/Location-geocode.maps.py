import re
import json
import time
import pandas as pd
from datetime import date
from geopy.geocoders import Nominatim
from geopy.point import Point
from requests.auth import HTTPBasicAuth
import requests
import os

from dotenv import load_dotenv

load_dotenv()   # this loads values from .env into environment variables

# Universal Variables
Today = str(date.today())
Directory = os.getcwd()


# WS1 Connection
# input("Server Number (If your Server is CN123 then input 123):\n")
InputURL = os.getenv("API_URL_PROD")
api_username = os.getenv("API_USERNAME_PROD")
api_password = os.getenv("API_PASSWORD_PROD")
api_key = os.getenv("API_KEY_PROD")

Headers = {'Accept': 'application/json', 'aw-tenant-code': api_key}
Auth = HTTPBasicAuth(api_username, api_password)
Path = "Exports/geocode/" + Today + "-" + "CN" + InputURL
Searchfilters = 'User=HealthStream'
Page = "0"
DeviceUrl = "https://cn" + InputURL + \
    ".awmdm.com/api/mdm/devices/search?page=" + Page + "&" + Searchfilters

# Create Directory
isExist = os.path.exists(Path)
if not isExist:
    os.makedirs(Path)

# Request
devicereq = requests.get(DeviceUrl, headers=Headers, auth=Auth)

# Load JSON data from response
data = json.loads(devicereq.text)
with open(os.path.join(Path, 'response_data.json'), 'w') as f:
    json.dump(data, f)

# Convert JSON to DataFrame
df = pd.json_normalize(data, record_path=['Devices'])

# Filter and rename columns
RenameDevices = df.rename(columns={'Udid': 'Udid', 'SerialNumber': 'SerialNuber', 'MacAddress': 'MacAddress',
                                   'Imei': 'IMEI', 'DeviceFriendlyName': 'DeviceFriendlyName',
                                   'LocationGroupName': 'LocationGroupName', 'UserName': 'UserName',
                                   'UserEmailAddress': 'UserEmailAddress', 'Ownership': 'Ownership',
                                   'Platform': 'Platform', 'Model': 'Model', 'OperatingSystem': 'OperatingSystem',
                                   'PhoneNumber': 'PhoneNumber', 'LastSeen': 'LastSeen',
                                   'EnrollmentStatus': 'EnrollmentStatus', 'LastEnrolledOn': 'LastEnrolledOn',
                                   'OEMInfo': 'OEMInfo', 'Uuid': 'Uuid', 'ModelId.Id.Value': 'ModelIdIdValue',
                                   'ModelId.Name': 'ModelIdName', 'Id.Value': 'IdValue'})
RenameDevices.to_csv(os.path.join(Path, 'RenameDevices.csv'), index=False)

increase = 0
appended_data = []
for i in range(len(RenameDevices)):
    DeviceID = str(RenameDevices.loc[i, 'IdValue'])
    GPSURL = "https://cn" + InputURL + \
        ".awmdm.com/api/mdm/devices/" + DeviceID + "/gps"
    GPSreq = requests.get(GPSURL, headers=Headers, auth=Auth)
    GPSReadJson = pd.read_json(GPSreq.text)
    appended_data.append(GPSReadJson)

appended_data = pd.concat(appended_data, ignore_index=False)
appended_data.to_csv(os.path.join(Path, 'appended_data.csv'), index=False)

# Clean up columns
CleanupCSV = appended_data.copy()
CleanupCSV['DeviceId'] = CleanupCSV['DeviceId'].apply(
    lambda x: int(x['Value']))
CleanupCSV['Id'] = CleanupCSV['Id'].apply(lambda x: int(x['Value']))
CleanupCSV = CleanupCSV.rename(columns={'DeviceId': 'IdValue'})
CleanupCSV.to_csv(os.path.join(Path, 'CleanupCSV.csv'), index=False)

# Merge DataFrames
RenameDevices['IdValue'] = pd.to_numeric(
    RenameDevices['IdValue'], errors='coerce', downcast='float')
CleanupCSV['IdValue'] = pd.to_numeric(
    CleanupCSV['IdValue'], errors='coerce', downcast='float')


# Drop rows with null values in 'IdValue' column
RenameDevices = RenameDevices.dropna(subset=['IdValue'])
CleanupCSV = CleanupCSV.dropna(subset=['IdValue'])

# Perform a left merge
GPSMerge = pd.merge(RenameDevices, CleanupCSV, on='IdValue', how='left')
GPSMerge.to_csv(os.path.join(Path, 'GPSMerge.csv'), index=False)

# Drop rows with null values in 'IdValue' column
RenameDevices = RenameDevices.dropna(subset=['IdValue'])
CleanupCSV = CleanupCSV.dropna(subset=['IdValue'])

# get location information
df_StreetAddress = []
df_DeviceId = []
geolocator = Nominatim(user_agent="WS1Test")
for i in range(len(GPSMerge)):
    DeviceID = str(GPSMerge.loc[i, 'IdValue'])
    Latitude = str(GPSMerge.loc[i, 'Latitude'])
    Longitude = str(GPSMerge.loc[i, 'Longitude'])
    # Add this line to print the coordinates
    print(f"Latitude: {Latitude}, Longitude: {Longitude}")
    if Latitude.lower() != 'nan' and Longitude.lower() != 'nan':
        Location = requests.get(
            "https://geocode.maps.co/reverse?lat=" + Latitude + "&lon=" + Longitude)
        data = json.loads(Location.text)
        # Extract the display_name and address
        display_name = data['display_name']
        address_dict = data['address']

        # Extract address components and replace missing values with empty string
        house_number = address_dict.get('house_number', '')
        road = address_dict.get('road', '')
        city = address_dict.get('city', '')
        state = address_dict.get('state', '')
        postcode = address_dict.get('postcode', '')
        country = address_dict.get('country', '')

        # Join the address components into a single string
        address = f"{house_number} {road}".strip()
        df_StreetAddress.append([display_name, address, city, state, postcode])
        time.sleep(1)
    else:
        df_StreetAddress.append("Unknown")

    df_DeviceId.append(DeviceID)

df_CombinedIds = pd.DataFrame(df_DeviceId, columns=['IdValue'])
df_StreetAddress = pd.DataFrame(df_StreetAddress, columns=['Address'])

StDF = df_CombinedIds.join(df_StreetAddress)

# Convert 'IdValue' column to string type
StDF['IdValue'] = StDF['IdValue'].astype(str)
GPSMerge['IdValue'] = GPSMerge['IdValue'].astype(str)

# Merge DataFrames
Final = pd.merge(StDF, GPSMerge, left_on='IdValue', right_on='IdValue')


# Save final result to CSV
Final.to_csv(os.path.join(Path, 'Final-' + Today + '.csv'), index=False)
