import os, errno, json

directory = 'C:\\Python\\TestDir' #We need double \ for windows paths because single \ is an escape character
file_name = 'SampleFile.txt'

#This code makes the directory if it doesn't already exist
try:
    os.mkdir(directory)
except OSError as e:
    if e.errno != errno.EEXIST:
        raise

#Define level up thresholdes
levelups = [250, 500, 750, 1000, 1500]


#This function creates a json file with the user's name and initial data
def create_json_file(file_directory, username, data):
    try:
        file_path = os.path.join(file_directory, f"{username}.json")
        with open(file_path, 'w') as json_file:
            json.dump(data, json_file, indent=4)
    except e:
        print(f"An error occurred: {e}")


#This function creates a json file with just the users twitch username
def create_empty_json_file(file_directory, username):
    try:
        file_path = os.path.join(file_directory, f"{username}.json")
        with open(file_path, 'w') as json_file:
            json.dump({"twitch_username":username}, json_file, indent=4)
    except e:
        print(f"An error occurred: {e}")


#This function erases existing data for a file and writes the new data
def replace_json_file(file_directory, username, new_data):
    try:
        file_path = os.path.join(file_directory, f"{username}.json")

        #Open with 'r+' to both read from and write to the file
        with open(file_path, 'r+') as json_file:
            data = json.load(json_file)
            data.update(new_data)
            json_file.seek(0)
            json.dump(data, json_file, indent=4)
            json_file.truncate()
    except e:
        print(f"An error occurred: {e}")


#This function takes in a username and their new points, and edits the points of their stored file
def edit_points(file_directory, username, points):
    try:
        file_path = os.path.join(file_directory, f"{username}.json")
        with open(file_path, 'r+') as json_file:
            data = json.load(json_file)
            data['points'] = points
            json_file.seek(0)
            json.dump(data, json_file, indent=4)
            json_file.truncate()
    except e:
        print(f"An error occurred: {e}")


#This function takes in a username and their new level, and edits the level of their stored file
def edit_level(file_directory, username, level):
    try:
        file_path = os.path.join(file_directory, f"{username}.json")
        with open(file_path, 'r+') as json_file:
            data = json.load(json_file)
            data['level'] = level
            json_file.seek(0)
            json.dump(data, json_file, indent=4)
            json_file.truncate()
    except e:
        print(f"An error occurred: {e}")


#This function takes in a username and xp to add, updates their xp, and checks if it needs to level them up
def add_xp(file_directory, username, xp):
    try:
        file_path = os.path.join(file_directory, f"{username}.json")
        with open(file_path, 'r+') as json_file:
            data = json.load(json_file)
            data['xp'] += xp

            level = 0
            # levelups = [250, 500, 750, 1000, 1500]
            # While loop iterates through levelups,
            # If current xp is greater than or equal to levelup threshold, increase level by 1
            while level < len(levelups) and data['xp'] >= levelups[level]:
                data['level'] += 1
                level += 1

            json_file.seek(0)
            json.dump(data, json_file, indent=4)
            json_file.truncate()
    except e:
        print(f"An error occurred: {e}")


#Create the initial data for the two files
user1_data = {"points":0, "level":0, "xp":0}
user1_name = "Mike"

user2_data = {"points":0, "level":0, "xp": 0}
user2_name = "Ai"

#Create the two json files
create_json_file(directory, user1_name, user1_data)
create_json_file(directory, user2_name, user2_data)

#Edit points and add xp to test the functions
edit_points(directory, user2_name, 5000)
edit_points(directory, user1_name, 6000)
add_xp(directory, user1_name, 650)
add_xp(directory, user2_name, 750)
