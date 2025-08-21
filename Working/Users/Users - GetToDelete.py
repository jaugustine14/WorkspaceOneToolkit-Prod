from datetime import date
from requests.auth import HTTPBasicAuth
import requests
import csv
import os

from dotenv import load_dotenv

load_dotenv()   # this loads values from .env into environment variables

# Users won't delete if they are enrolled on any device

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
URL = "https://cn" + InputURL + ".awmdm.com/api/system/users/"
UsersToDelete = f'{Path}/UsersToDelete-{Today}.csv'
isExist = os.path.exists(Path)
if not isExist:
    os.makedirs(Path)


# read the CSV file
with open(UsersToDelete, newline='') as csvfile:
    reader = csv.DictReader(csvfile)
    for row in reader:
        # extract id
        id = row["Id.Value"]
        # build the API url
        api_url = URL + f'{id}/delete'
        # send the DELETE request
        response = requests.delete(api_url, headers=Headers, auth=Auth)

        # print the response (for debugging purposes)
        print(response)
        print(response.text)
