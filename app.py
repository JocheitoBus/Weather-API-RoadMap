from flask import Flask, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_caching import Cache
import requests


API_KEY = 'YRDMWASWKGSLNYD5YXCYU95MQ'
BASE_URL = 'https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/'

# REDIS config.

config = {
    "CACHE_TYPE": "RedisCache",
    "CACHE_REDIS_URL": "redis://127.0.0.1:6379/0",
    "CACHE_DEFAULT_TIMEOUT": 300 # Tiempo de vida por defecto (5 min)
}

app = Flask(__name__)
app.config.from_mapping(config)
cache = Cache(app)

# Limitar peticiones por minuto.

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://",
)

# GET mothod.

@app.route('/weather/<city>',methods=['GET'])
@limiter.limit('10 per minute')
@cache.memoize(timeout=600)
def getWeather(city):
    url = f"{BASE_URL}{city}?unitGroup=metric&key={API_KEY}&contentType=json"
    print(f"### LLAMADA REAL A VISUAL CROSSING: {city} ###")

    try:
        response = requests.get(url)

        if response.status_code == 200:
            return response.json()
        else:
            return jsonify({"error": "No se pudo obtener el clima"}), response.status_code

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# APP DEBUG

if __name__ == '__main__':
    app.run(debug=True)