import FileEditor as fe
from gameThings import *
from botThings import *

def main():
    directory = 'C:\\Python\\TestDir'
    #Create the initial data for the two files
    user1_data = {"points":0, "level":0, "xp":0}
    user1_name = "Mike"

    user2_data = {"points":0, "level":0, "xp": 0}
    user2_name = "Ai"

    #Create the two json files
    fe.create_json_file(directory, user1_name, user1_data)
    fe.create_json_file(directory, user2_name, user2_data)

    #Edit points and add xp to test the functions
    fe.edit_points(directory, user2_name, 5000)
    fe.edit_points(directory, user1_name, 6000)
    fe.add_xp(directory, user1_name, 650)
    fe.add_xp(directory, user2_name, 750)