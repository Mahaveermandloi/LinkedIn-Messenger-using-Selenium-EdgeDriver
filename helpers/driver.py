from selenium import webdriver
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.edge.options import Options as EdgeOptions
from config import EDGE_DRIVER_PATH

def start_edge_driver(headless=False):
    options = EdgeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-blink-features=AutomationControlled")
    if headless:
        options.add_argument("--headless=new")

    service = EdgeService(EDGE_DRIVER_PATH)
    return webdriver.Edge(service=service, options=options)
