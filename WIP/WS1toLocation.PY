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
# input("Server Number (If your Server is CN123 then input 123):\n")
InputURL = os.getenv("API_URL_PROD")
api_username = os.getenv("API_USERNAME_PROD")
api_password = os.getenv("API_PASSWORD_PROD")
api_key = os.getenv("API_KEY_PROD")

Headers = {'Accept': 'application/json', 'aw-tenant-code': api_key}
Auth = HTTPBasicAuth(api_username, api_password)
Path = "Exports/" + Today + "-" + "CN" + InputURL
Searchfilters = 'User=181049'
Page = "0"
DeviceUrl = "https://cn" + InputURL + \
    ".awmdm.com/api/mdm/devices/search?page=" + Page + "&" + Searchfilters

# Create Directory
isExist = os.path.exists(Path)
if not isExist:
    os.makedirs(Path)

# Request
devicereq = requests.get(DeviceUrl, headers=Headers, auth=Auth)

# #WriteResponse
with open(os.path.join(Path, 'Response-' + Today + '.txt'), 'w') as responsejson:
    responsejson.write(devicereq.text)

# hack to get json files combined
# def get_files(path):
#     all_files =[]
#     for root, dirs, files in os.walk(path):
#         files = glob.glob(os.path.join(root,'*.json'))
#         for f in files:
#             all_files.append(os.path.abspath(f))
#     return all_files

# songs = get_files(Path)

# song_list = []
# for song in songs:
#     with open (song) as doc:
#         exp = json.load(doc)
#         song_list.append(exp)

# df2 = pd.DataFrame(song_list)
# df2.to_json('df2.iloc.json', orient='records')
# df3 = pd.read_json('df2.iloc.json')

# with open (os.path.join(Path, 'Response-' + Today + '.txt'), 'w') as responsejson:
#     responsejson.write(combined_json.join)

# Converting From JSON to CSV Format
with open(os.path.join(Path, 'Response-' + Today + '.txt', ), 'r') as readjson:
    data = json.loads(readjson.read())

df = pd.json_normalize(data, record_path=['Devices'])

# Write to CSV
df.to_csv(os.path.join(Path, 'Devices-' + Today + '.csv'), index=False)

# Read CSV
AllDevices = pd.read_csv(os.path.join(Path, 'Devices-' + Today + '.csv'))

# Remove Unneeded Data
# FilterDevices = AllDevices.drop(columns=['TimeZone', 'EasId', 'AssetNumber', 'DeviceReportedName', 'DataProtectionStatus', 'ComplianceStatus', 'CompromisedStatus', 'LastComplianceCheckOn', 'LastCompromisedCheckOn', 'IsSupervised', 'VirtualMemory','IsDeviceDNDEnabled', 'IsDeviceLocatorEnabled', 'IsCloudBackupEnabled', 'IsActivationLockEnabled','IsNetworkTethered', 'BatteryLevel', 'IsRoaming', 'SystemIntegrityProtectionEnabled', 'ProcessorArchitecture',	'TotalPhysicalMemory',	'AvailablePhysicalMemory',	'OSBuildVersion',	'DeviceCellularNetworkInfo',	'EnrollmentUserUuid',	'ManagedBy',	'WifiSsid', 'LocationGroupId.Id.Value',	'LocationGroupId.Name',	'LocationGroupId.Uuid',	'UserId.Id.Value',	'UserId.Name',	'UserId.Uuid',	'PlatformId.Id.Value',	'PlatformId.Name'], axis=1).head()
# FilterDevices.to_csv(os.path.join(Path, 'FilterDevices-' + Today + '.csv'),index=False)

# #Read CSV
# FilterDevices = pd.read_csv(os.path.join(Path, 'FilterDevices-' + Today + '.csv'))

# Rename Column Headers to remove .
RenameDevices = AllDevices.rename(columns={'Udid': 'Udid', 'SerialNumber': 'SerialNuber', 'MacAddress': 'MacAddress', 'Imei': 'IMEI', 'DeviceFriendlyName': 'DeviceFriendlyName', 'LocationGroupName': 'LocationGroupName',	'UserName': 'UserName', 'UserEmailAddress': 'UserEmailAddress', 'Ownership': 'Ownership',	'Platform': 'Platform',
                                  'Model': 'Model', 'OperatingSystem': 'OperatingSystem',	'PhoneNumber': 'PhoneNumber', 'LastSeen': 'LastSeen',	'EnrollmentStatus': 'EnrollmentStatus', 'LastEnrolledOn': 'LastEnrolledOn', 'OEMInfo': 'OEMInfo', 'Uuid': 'Uuid',	'ModelId.Id.Value': 'ModelIdIdValue',	'ModelId.Name': 'ModelIdName',	'Id.Value': 'IdValue'})
RenameDevices.to_csv(os.path.join(Path, 'RenameDevices-' + Today + '.csv'))

# Read CSV
# RenameDevices = pd.read_csv(os.path.join(Path, 'RenameDevices-' + Today + '.csv'))
# print(RenameDevices.IdValue)

increase = 0
appended_data = []
for i in range(len(RenameDevices)):
    DeviceID = str(RenameDevices.loc[i, 'IdValue'])
    # print(DeviceID)
    GPSURL = "https://cn" + InputURL + \
        ".awmdm.com/api/mdm/devices/" + DeviceID + "/gps"
    GPSreq = requests.get(GPSURL, headers=Headers, auth=Auth,)
    # print(GPSreq)
    GPSReadJson = pd.read_json(GPSreq.text)
    # print(GPSReadJson)
    appended_data.append(GPSReadJson)


appended_data = pd.concat(appended_data, ignore_index=False)
# Write dataframe to CSV
appended_data.to_csv(os.path.join(
    Path, 'GPSDevices-' + Today + '.csv'), index=False)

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
RenameDevices = pd.read_csv(os.path.join(
    Path, 'RenameDevices-' + Today + '.csv'))

Left = RenameDevices
Right = CleanupCSV

GPSMerge = pd.merge_asof(Left, Right, on='IdValue')
# Write to CSV
GPSMerge.to_csv(os.path.join(
    Path, 'GPSMergeFinal-' + Today + '.csv'), index=False)
# Read to CSV
GPSMergeFinal = pd.read_csv(os.path.join(
    Path, 'GPSMergeFinal-' + Today + '.csv'))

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
