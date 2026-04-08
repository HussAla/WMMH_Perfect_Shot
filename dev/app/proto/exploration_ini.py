import configparser

# config = configparser.ConfigParser()
config2 = configparser.ConfigParser()

config2["Settings"] = {
    "sound" : "True",
    "dark_mode" : "True",
    "realism" : "7"
}

with open("exploration.ini", "w") as file:
    config2.write(file)

# config.read("test.ini")
config_read = configparser.ConfigParser()
realism_value = config_read.getint("Settings", "realism")
print(realism_value + 5)
# realism_str = config["Settings"]["realism"]
# # print(realism_str + 5)
# sound_str = config_read["Settings"]["sound"]
# print(sound_str)