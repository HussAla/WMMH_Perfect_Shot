import json

profile_list = []
profile1 = {"name" : "abc",
           "money" : 43,
           }

profile2 = {"name": "ccc",
            "money" : 90}

profile_list.append(profile1)
profile_list.append(profile2)

with open("proto_folder/exploration.json", mode="w", encoding="utf-8") as write_file:
    json.dump(profile_list, write_file)

with open("proto_folder/exploration.json", mode="r") as file:
    data = json.load(file)

print(data[1])
print(data[1]["name"])


