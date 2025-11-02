from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time, random

def scroll_to_bottom(driver, pause=1.0, max_scrolls=8):
    last_height = driver.execute_script("return document.body.scrollHeight")
    for _ in range(max_scrolls):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(pause + random.random())
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height

def get_connection_profile_links(driver, max_links=100):
    driver.get("https://www.linkedin.com/mynetwork/invite-connect/connections/")
    WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.TAG_NAME, "main")))
    scroll_to_bottom(driver)

    anchors = driver.find_elements(By.XPATH, "//a[contains(@href, '/in/')]")
    links = list({a.get_attribute("href").split("?")[0] for a in anchors if a.get_attribute("href")})
    print(f"📄 Found {len(links[:max_links])} profiles.")
    return links[:max_links]
