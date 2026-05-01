import configparser

config2 = configparser.ConfigParser()


config2.read("dev/app/proto/exploration.ini")
# config2["Firas"]["test"] = "0"
config2["Fofo"] = {
    "test" : "0"
}
with open("dev/app/proto/exploration.ini", "w") as file:
    config2.write(file)

