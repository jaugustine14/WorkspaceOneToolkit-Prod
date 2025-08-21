import numpy as np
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
Path = "Exports/" + Today + "-" + "CN" + InputURL
Searchfilters = 'User=127049'
Page = "0"
DeviceUrl = "https://cn" + InputURL + \
    ".awmdm.com/api/mdm/devices/search?page=" + Page + "&" + Searchfilters

# Request
devicereq = requests.get(DeviceUrl, headers=Headers, auth=Auth)

# Load JSON data from response
data = json.loads(devicereq.text)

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

# Clean up columns
CleanupCSV = appended_data.copy()
CleanupCSV['DeviceId'] = CleanupCSV['DeviceId'].replace(
    r"[^0-9]", "", regex=True)
CleanupCSV['Id'] = CleanupCSV['Id'].replace(r"[^0-9]", "", regex=True)
CleanupCSV = CleanupCSV.rename(columns={'DeviceId': 'IdValue'})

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

# Drop rows with null values in 'IdValue' column
RenameDevices = RenameDevices.dropna(subset=['IdValue'])
CleanupCSV = CleanupCSV.dropna(subset=['IdValue'])

df_StreetAddress = []
df_DeviceId = []
geolocator = Nominatim(user_agent="geoapiExercises")
for i in range(len(GPSMerge)):
    DeviceID = str(GPSMerge.loc[i, 'IdValue'])
    Latitude = str(GPSMerge.loc[i, 'Latitude'])
    Longitude = str(GPSMerge.loc[i, 'Longitude'])
    # Add this line to print the coordinates
    print(f"Latitude: {Latitude}, Longitude: {Longitude}")
    if Latitude.lower() != 'nan' and Longitude.lower() != 'nan':
        Location = geolocator.reverse(Point(Latitude + "," + Longitude))
        df_StreetAddress.append(Location.address)
        time.sleep(2)
    else:
        df_StreetAddress.append("Unknown")

# Load the CSV files
RenameDevices = pd.read_csv('RenameDevices.csv')
SiteData = pd.read_csv('SiteData.csv')
GPSData = pd.read_csv('GPSData.csv')

# Clean up the SiteData DataFrame
StDF = SiteData[['Site ID', 'Address']]
StDF = StDF.rename(columns={'Site ID': 'IdValue'})

# Clean up the GPSData DataFrame
CleanupCSV = GPSData[['Device ID', 'Latitude', 'Longitude']]
CleanupCSV = CleanupCSV.rename(columns={'Device ID': 'IdValue'})

# Convert the IdValue columns to float data type, handling non-numeric values
RenameDevices['IdValue'] = pd.to_numeric(
    RenameDevices['IdValue'], errors='coerce')
CleanupCSV['IdValue'] = pd.to_numeric(CleanupCSV['IdValue'], errors='coerce')

# Drop rows with NaN in the IdValue column
RenameDevices = RenameDevices.dropna(subset=['IdValue'])
CleanupCSV = CleanupCSV.dropna(subset=['IdValue'])

# Sort both DataFrames by 'IdValue' and reset the index
RenameDevices = RenameDevices.sort_values(by='IdValue').reset_index(drop=True)
CleanupCSV = CleanupCSV.sort_values(by='IdValue').reset_index(drop=True)

# Convert 'IdValue' columns to float64 data type
RenameDevices['IdValue'] = RenameDevices['IdValue'].astype('float64')
CleanupCSV['IdValue'] = CleanupCSV['IdValue'].astype('float64')

# Merge RenameDevices and CleanupCSV DataFrames using pd.merge_asof()
GPSMerge = pd.merge_asof(RenameDevices, CleanupCSV, on='IdValue')

# Convert the 'IdValue' column in both StDF and GPSMerge DataFrames to string data type
StDF['IdValue'] = StDF['IdValue'].astype(str)
GPSMerge['IdValue'] = GPSMerge['IdValue'].astype(str)

# Initialize the geolocator
geolocator = Nominatim(user_agent="myGeocoder")

# Add location data to the DataFrame
for index, row in GPSMerge.iterrows():
    Latitude = row['Latitude']
    Longitude = row['Longitude']

    if not np.isnan(Latitude) and not np.isnan(Longitude):
        Location = geolocator.reverse(Point(f"{Latitude}, {Longitude}"))
        if Location and Location.address:
            GPSMerge.at[index, 'Location'] = Location.address

# Merge StDF and GPSMerge DataFrames
Final = pd.merge(StDF, GPSMerge, left_on='IdValue', right_on='IdValue')

# Save the output to a CSV file
Final.to_csv('Output.csv', index=False)
