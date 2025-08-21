import json
import pandas as pd
from datetime import date
from requests.auth import HTTPBasicAuth
import requests
import csv
import os

from dotenv import load_dotenv

load_dotenv()   # this loads values from .env into environment variables

# UniversalVariables
Today = str(date.today())
Directory = os.getcwd()
# Comment out the next line and uncomment the second line if you'd like to use environment varibles instead of manually typing the server URL
InputURL = input("Server Number (If your Server is CN123 then input 123):\n")
# InputURL = os.getenv("API_URL_PROD")
# InputAPIKey = input('Input API KEY?\n')
# InputUsername = input('Username?\n')
# InputPassword = input('Password?\n')
Username = r'username'  # InputUsername
Password = 'Password'  # InputPassword
# InputAPIKey (1234prod)
APIKey = 'apikey'

Headers = {'Accept': 'application/json', 'aw-tenant-code': APIKey}
Auth = HTTPBasicAuth(Username, Password)
Path = "Exports/" + Today + "-" + "CN" + InputURL + "(Prod)"
URL = "https://cn" + InputURL + \
    ".awmdm.com/api/system/users/search?locationgroupId=56789&SecurityType=1&PageSize=60000"
isExist = os.path.exists(Path)
if not isExist:
    os.makedirs(Path)

# Request
req = requests.get(URL, headers=Headers, auth=Auth)
# print(req.text) #testing repsonse

# WriteResponse
with open(os.path.join(Path, 'Response-' + Today + '.txt'), 'w', encoding='utf-8') as responsejson:
    responsejson.write(req.text)


# Converting From JSON to CSV Format
with open(os.path.join(Path, 'Response-' + Today + '.txt'), 'r', encoding='utf-8') as readjson:
    data = json.loads(readjson.read())


df = pd.json_normalize(data['Users'])

# Write to CSV
df.to_csv(os.path.join(Path, 'Users-' + Today + '.csv'),
          index=False, encoding='utf-8')


# Filter to Delete List Based of Inactive Status and Directory User
alluserscsv = pd.read_csv(os.path.join(
    Path, 'Users-' + Today + '.csv'), low_memory=False)
InactiveDirectoryUserscsv = alluserscsv[((alluserscsv['EnrolledDevicesCount'] == 0) |
                                         # SecurityType'] == 1 is Active Directory SecurityType'] == 0 is basic Workspace One accounts
                                         (alluserscsv['SecurityType'] == 1) |
                                         (alluserscsv['EnrolledDevicesCount'].isna()))]
InactiveDirectoryUserscsv.to_csv(os.path.join(
    Path, 'UsersToDelete-' + Today + '.csv'), index=False)
