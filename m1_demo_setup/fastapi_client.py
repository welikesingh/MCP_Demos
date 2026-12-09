# FastAPI client: the developer must already know each URL and its parameters.
import requests

BASE_URL = "http://127.0.0.1:8000"

# 1. No built-in discovery for the client: the URLs below are hard-coded
#    (a human reads http://127.0.0.1:8000/docs to learn them).

# 2. Call an endpoint
response = requests.get(f"{BASE_URL}/multiply", params={"a": 6, "b": 7})
print("GET /multiply ->", response.json())

response = requests.get(f"{BASE_URL}/add", params={"a": 6, "b": 7})
print("GET /add      ->", response.json())
