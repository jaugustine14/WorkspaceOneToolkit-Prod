import pandas as pd
import csv
import requests
from requests.auth import HTTPBasicAuth
from datetime import datetime, timedelta, date
import os

from dotenv import load_dotenv

load_dotenv()   # this loads values from .env into environment variables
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
isExist = os.path.exists(Path)
if not isExist:
    os.makedirs(Path)

filename = Path + '/Devices' + '(Prod)' + InputURL + '.csv'
# Read the CSV file
df = pd.read_csv(filename)

# Count occurrences of each IMEI
imei_counts = df['IMEI'].value_counts()

# Add a column for duplicates and flagged for deletion
if 'duplicates' not in df.columns:
    df['duplicates'] = ''
if 'flaggedfordeletion' not in df.columns:
    df['flaggedfordeletion'] = ''

# Flag duplicates
for imei, count in imei_counts.items():
    if imei == '':
        continue  # ignore blank IMEIs
 # Get indices of duplicate IMEIs
    duplicate_indices = df.index[df['IMEI'] == imei].tolist()

    # Get LastSeen dates for sorting
    last_seen_dates = df.loc[duplicate_indices, 'LastSeen'].tolist()

    # Find most recent device
    most_recent_index = duplicate_indices[last_seen_dates.index(
        max(last_seen_dates))]

    for index in duplicate_indices:
        # Ensure 'Ownership' exists and check for 'E' before flagging
        if 'Ownership' in df.columns and df.at[index, 'Ownership'] == 'E':
            continue  # Ignore BYOD devices

        if index != most_recent_index:
            df.at[index, 'flaggedfordeletion'] = 'Delete'

# Write the updated rows back to the CSV file
df.to_csv(filename, index=False)
