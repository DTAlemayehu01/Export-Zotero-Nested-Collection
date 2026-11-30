#!/usr/bin/env python3

import requests
import os
import shutil
from urllib.parse import urlparse, unquote

base_url = "http://localhost:23119/api/users/0/collections"
citation_endpoint = lambda id: f"/{id}/items?format=biblatex"
attachment_endpoint = lambda id: f"/{id}/items?itemType=attachment"
collections = requests.get(base_url).json()

class collection_object:
    # key
    # library.name
    def __init__(self, key, name, parent):
        self.key = key
        self.name = name
        self.parent = parent
        self.citation_url = base_url + citation_endpoint(self.key)
        self.attachment_url = base_url + attachment_endpoint(self.key) 
        self.biblatex = requests.get(self.citation_url).text
        self.attachments = requests.get(self.attachment_url).json()
        self.collections = []

class collection_parent:
    def __init__(self):
        self.name = 'Zotero'
        self.collections = []

def recursive_mkdir(current_dir, root_object):
    """Enter root collector to make file backups"""
    for object in root_object.collections:
        new_path = os.path.join(current_dir, object.name)
        new_file = os.path.join(new_path, "reference.bib")
        os.mkdir(new_path)
        for attachment_object in object.attachments:
            file = unquote(urlparse(attachment_object['links']['enclosure']['href']).path)
            file_name = os.path.basename(file)
            shutil.copy(file, os.path.join(new_path, file_name))
        with open(new_file, "w", encoding="utf-8") as f:
            f.write(object.biblatex)
        recursive_mkdir(new_path, object)

root = collection_parent()
collection_index = {}
for collection in collections:
    new_collection = collection_object(
        collection['key'],
        collection['data']['name'],
        collection['data']['parentCollection']
    )
    collection_index[new_collection.key] = new_collection
for key in collection_index.keys():
    current_collection = collection_index[key]
    ascendant = collection_index[key].parent
    if ascendant:
        collection_index[ascendant].collections.append(current_collection)
    else:
        root.collections.append(current_collection)

os.mkdir("Zotero")
recursive_mkdir("Zotero", root)
print("done!")
