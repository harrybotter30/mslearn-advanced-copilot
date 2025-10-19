import json
from os.path import dirname, abspath, join
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi import HTTPException
from typing import List, Dict, Any


current_dir = dirname(abspath(__file__))
wellknown_path = join(current_dir, ".well-known")
historical_data = join(current_dir, "weather.json")

app = FastAPI()
app.mount("/.well-known", StaticFiles(directory=wellknown_path), name="static")


# load historical json data and serialize it:
with open(historical_data, "r") as f:
    data = json.load(f)

@app.get('/')
def root():
    """
    Redirect to the interactive API docs page.

    Returns:
        fastapi.responses.RedirectResponse: Redirect to /docs (client typically
        follows the redirect and receives a 200 page).
    """
    return RedirectResponse(url='/docs', status_code=301)


@app.get('/countries')
def countries() -> List[str]:
    """
    Return the list of available countries/regions.

    Returns:
        List[str]: Sorted list of country names available in the historical data.
    """
    return sorted(list(data.keys()))


@app.get('/countries/{country}')
def cities(country: str) -> List[str]:
    """
    Return the list of cities for the given country/region.

    Parameters:
        country (str): Country/region name.

    Returns:
        List[str]: Sorted list of city names for the requested country.

    Raises:
        HTTPException: 404 if the country is not found.
    """
    try:
        return sorted(list(data[country].keys()))
    except KeyError:
        raise HTTPException(status_code=404, detail="Country not found")


@app.get('/countries/{country}/{city}/{month}')
def monthly_average(country: str, city: str, month: str) -> Any:
    """
    Return the monthly average data for a city.

    Parameters:
        country (str): Country/region name.
        city (str): City name.
        month (str): Month identifier.

    Returns:
        Any: The requested monthly data structure.

    Raises:
        HTTPException: 404 if country, city or month is not found.
    """
    try:
        return data[country][city][month]
    except KeyError:
        raise HTTPException(status_code=404, detail="Data not found")

# Generate the OpenAPI schema:
openapi_schema = app.openapi()
with open(join(wellknown_path, "openapi.json"), "w") as f:
    json.dump(openapi_schema, f)