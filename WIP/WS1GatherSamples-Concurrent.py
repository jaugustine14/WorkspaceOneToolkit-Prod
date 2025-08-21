# [Done] exited with code=0 in 1408.638 seconds - without concurrent
# [Done] exited with code=0 in 1089.101 seconds - with concurrent
from concurrent.futures import ThreadPoolExecutor
import time
import glob
import json
import pandas as pd
from datetime import date
from geopy.geocoders import Nominatim
from geopy.point import Point
from requests.auth import HTTPBasicAuth
import requests
import csv
import os

from dotenv import load_dotenv

load_dotenv()   # this loads values from .env into environment variables

# UniversalVariables
Today = str(date.today())
Directory = os.getcwd()

# WS1 Connetion
InputURL = str(1234)
Username = 'username'
Password = 'password'
APIKey = 'apikey'
Headers = {'Accept': 'application/json', 'aw-tenant-code': APIKey}
Auth = requests.auth.HTTPBasicAuth(Username, Password)
GroupID = str(2349)  # 1234 Prd

# File Structure
Path = os.path.join(Directory, "SampleFiles", f"{Today}-CN{InputURL}")
os.makedirs(Path, exist_ok=True)

# Request URLS
Page = "0"
DeviceUrl = f"https://cn{InputURL}.awmdm.com/api/mdm/devices/search?page={Page}"
UserURL = f"https://cn{InputURL}.awmdm.com/api/system/users/search?locationgroupId={GroupID}"


# Request
devicereq = requests.get(DeviceUrl, headers=Headers, auth=Auth)
userreq = requests.get(UserURL, headers=Headers, auth=Auth)


# Output
with open(os.path.join(Path, 'Device-Response-' + Today + '.json'), 'w') as responsejson:
    responsejson.write(devicereq.text)
with open(os.path.join(Path, 'User-Response-' + Today + '.json'), 'w') as responsejson:
    responsejson.write(userreq.text)

# Converting From JSON to CSV Format
with open(os.path.join(Path, 'Device-Response-' + Today + '.json', ), 'r') as readjson:
    data = json.loads(readjson.read())

# Normalization of Responses
df_devices = pd.json_normalize(data, record_path=['Devices'])

# Write to CSV
df_devices.to_csv(os.path.join(
    Path, 'Normalized-Devices-' + Today + '.csv'), index=False)

# Open CSV
GPSDevices = pd.read_csv(os.path.join(
    Path, 'Normalized-Devices-' + Today + '.csv'))
print(GPSDevices)

# GPS Data Gathering
# increase = 0
# appended_data = []
# for i in range(len(GPSDevices)):
#     DeviceID = str(GPSDevices.loc[i,'Udid'])
#     print(DeviceID)
#     GPSURL = f"https://cn{InputURL}.awmdm.com/api/mdm/devices/gps/?Searchby=Udid&id={DeviceID}"
#     GPSreq =  requests.get(GPSURL, headers=Headers, auth=Auth,)
#     GPSReadJson = pd.read_json(GPSreq.text)
#     appended_data.append(GPSReadJson)

increase = 0
appended_data = []


def fetch_data(i):
    DeviceID = str(GPSDevices.loc[i, 'Udid'])
    GPSURL = f"https://cn{InputURL}.awmdm.com/api/mdm/devices/gps/?Searchby=Udid&id={DeviceID}"
    GPSreq = requests.get(GPSURL, headers=Headers, auth=Auth,)
    GPSReadJson = pd.read_json(GPSreq.text)
    appended_data.append(GPSReadJson)


with ThreadPoolExecutor() as executor:
    futures = [executor.submit(fetch_data, i) for i in range(len(GPSDevices))]

# GPS Output
# with open (os.path.join(Path, 'GPS-Response-' + Today + '.json'), 'w') as responsejson:
#     responsejson.write(GPSreq.text)

# Write dataframe to CSV
appended_data = pd.concat(appended_data, ignore_index=False)
appended_data.to_csv(os.path.join(
    Path, 'GPSDevices-' + Today + '.csv'), index=False)


# Cleanup
# Read CSV
CleanupCSV = pd.read_csv(os.path.join(Path, 'GPSDevices-' + Today + '.csv'))

CleanupCSV['DeviceId'] = CleanupCSV['DeviceId'].replace(
    r"[^0-9]", "", regex=True)
CleanupCSV['Id'] = CleanupCSV['Id'].replace(r"[^0-9]", "", regex=True)
# merged_inner = pd.merge(left = RenameDevices, right= CleanupCSV)
CleanupCSV = CleanupCSV.rename(columns={'DeviceId': 'IdValue'})
# Write to CSV
CleanupCSV.to_csv(os.path.join(
    Path, 'GPSMerge-' + Today + '.csv'), index=False)

# Read CSV
CleanupCSV = pd.read_csv(os.path.join(Path, 'GPSMerge-' + Today + '.csv'))
# RenameDevices = pd.read_csv(os.path.join(Path, 'RenameDevices-' + Today + '.csv'))

# Left = RenameDevices
# Right = CleanupCSV

# GPSMerge = pd.merge_asof(Left, Right, on='IdValue')

# Write to CSV
# GPSMerge.to_csv(os.path.join(Path, 'GPSMergeFinal-' + Today + '.csv'),index=False)
# Read to CSV
GPSMergeFinal = pd.read_csv(os.path.join(Path, 'GPSMerge-' + Today + '.csv'))

# GPS to Location Requests
df_StreetAddress = []
df_DeviceId = []
df_LocationAddress = []
geolocator = Nominatim(user_agent="geoapiExercises")
for i in range(len(GPSMergeFinal)):
    DeviceID = str(GPSMergeFinal.loc[i, 'IdValue'])

    Latitude = str(GPSMergeFinal.loc[i, 'Latitude'])
    Longitude = str(GPSMergeFinal.loc[i, 'Longitude'])
    Location = geolocator.reverse(Point(Latitude+","+Longitude))
    LocationAddress = df_StreetAddress.append(Location.address)
    time.sleep(2)

for i in range(len(GPSMergeFinal)):
    DeviceID = str(GPSMergeFinal.loc[i, 'IdValue'])
    df_DeviceId.append(DeviceID)
df_CombinedIds = pd.DataFrame(df_DeviceId, columns=['IdValue'])
df_StreetAddress = pd.DataFrame(df_StreetAddress)


StDF = df_CombinedIds.join(df_StreetAddress)

StDF.to_csv(os.path.join(Path, 'StDF-' + Today + '.csv'), index=False)

# Read CSV
StDF = pd.read_csv(os.path.join(Path, 'StDF-' + Today + '.csv'))


Left = StDF
Right = GPSMergeFinal


Final = pd.merge(Left, Right, left_on='IdValue', right_on='IdValue')
# Write to CSV
Final.to_csv(os.path.join(Path, 'Final-' + Today + '.csv'), index=False)
