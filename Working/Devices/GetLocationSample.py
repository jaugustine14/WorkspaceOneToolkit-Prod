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
load_dotenv()   # this loads values from .env into environment variables

# Universal Variables
Today = str(date.today())
Directory = os.getcwd()

Path = "Exports/" + Today + "-" + "Samples"

# Create Directory
isExist = os.path.exists(Path)
if not isExist:
    os.makedirs(Path)

# Best
blatitude = "45.7549"
blongitude = "-92.0736"

# Average
alatitude = "81.2506"
alongitude = "-43.8314"

# Worst
wlatitude = "23.7579"
wlongitude = "-07.9118"

data = []
# get location information
geolocator = Nominatim(user_agent="CompanyWS1Samples")
location = geolocator.reverse(
    blatitude + "," + blongitude, addressdetails=True, zoom=30)
print(f"Best: {location}")
print(f"Best: {location.address}")
print(f"Best: {location.raw}")

# extract relevant information
address = location.raw['address']
display_name = location.raw['display_name']
house_number = address.get('house_number', '')
road = address.get('road', '')
town = address.get('town', '')
county = address.get('county', '')
state = address.get('state', '')
postcode = address.get('postcode', '')

# create dataframe
data = {'display_name': [display_name],
        'house_number': [house_number],
        'road': [road],
        'town': [town],
        'county': [county],
        'state': [state],
        'postcode': [postcode]}
df = pd.DataFrame(data)

# save dataframe to file
filename = f"{Directory}/{Path}/location_info.csv"
df.to_csv(filename, index=False)

location = geolocator.reverse(
    alatitude + "," + alongitude, addressdetails=True, zoom=30)
print(f"Average: {location}")
print(f"Average: {location.address}")
print(f"Average: {location.raw}")

location = geolocator.reverse(
    wlatitude + "," + wlongitude, addressdetails=True, zoom=30)
print(f"Worst: {location}")
print(f"Worst: {location.address}")
print(f"Worst: {location.raw}")
