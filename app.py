from flask import Flask, render_template, request
import requests
import datetime as dt
app = Flask(__name__) #laver en instance af flask -- denne optræder som __main__

# placeholder full URL
url = "https://api.open-meteo.com/v1/forecast"
# mulige steder at request data fra:
places = {
    "Nykøbing Sjælland": {
        "longitude": 11.6653943,
        "latitude": 55.9260812
    },
    "Holbæk": {
        "longitude": 11.717578,
        "latitude": 55.7175
    }
}

place = "Holbæk" # default sted -- koden virker kun med en eksisterende place værdi o.o


@app.route('/', methods=["GET", "POST"]) # # kører når app.route ikke er på et subdomain -- indikeret af '/'
def index(): # funktionem som køreres når app.route er '/'
    global place

    # dette tjekker om inputfeltet fra hjemmesiden har en key som passer i places, og sætter place til den værdi, skulle det være tilfældet
    if request.form.get("place") in places:
        place = request.form.get("place")
        
    querystring = {
        "longitude": places[place]["longitude"],
        "latitude": places[place]["latitude"],
        "hourly":"temperature_2m,apparent_temperature,precipitation,rain,wind_speed_10m",
        "daily":"sunrise,sunset",
        "timezone":"Europe/Berlin",
        "forecast_days":"3",
        "models":"dmi_harmonie_arome_europe"}

    hour = int(dt.datetime.now().strftime("%H")) # der gemmes en int værdi, som er den specifikke timen af klokken -- indikeret af "%H"

    response = requests.get(url, params=querystring) # henter data fra API'en
    data = response.json() # omdanner dataen til JSON format

    hourly = data["hourly"] # peger på "hourly" dictionary osv..
    daily = data["daily"]
    unit = data["hourly_units"]

    units = {
        "tempunit": unit["temperature_2m"],
        "windunit": unit["wind_speed_10m"]
    }

    frontend_parameters = {
        "temp0": hourly["temperature_2m"][hour + 0],
        "temp1": hourly["temperature_2m"][hour + 1],
        "temp2": hourly["temperature_2m"][hour + 2],
        "temp3": hourly["temperature_2m"][hour + 3],
        "temp4": hourly["temperature_2m"][hour + 4],
        "tempfeel": hourly["apparent_temperature"][hour],
        "maxtemp": max(hourly["temperature_2m"][0:25]),
        "mintemp": min(hourly["temperature_2m"][0:25]),
        "windspeed": hourly["wind_speed_10m"][hour],
        "rain0": hourly["precipitation"][hour + 0],
        "rain1": hourly["precipitation"][hour + 1],
        "rain2": hourly["precipitation"][hour + 2],
        "rain3": hourly["precipitation"][hour + 3],
        "rain4": hourly["precipitation"][hour + 4],
        
        "sunrise":daily["sunrise"][0][11:16],
        "sunset":daily["sunset"][0][11:16]
    }
    return render_template(
        "index.html", 
        **frontend_parameters, # ** + variabel/dict navn gør så alle værdierne kan vises på front end
        **units,
        place=place,
        date=dt.date.today().strftime('%d/%m/%y'),
        hour=hour
    )

if __name__ == "__main__":
    app.run(port=8080) #kører flask!