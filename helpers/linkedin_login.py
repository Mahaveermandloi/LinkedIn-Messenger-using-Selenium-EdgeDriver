from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

def login_linkedin(driver, email, password):
    driver.get("https://www.linkedin.com/login")
    wait = WebDriverWait(driver, 15)
    email_el = wait.until(EC.presence_of_element_located((By.ID, "username")))
    email_el.clear()
    email_el.send_keys(email)

    pw_el = driver.find_element(By.ID, "password")
    pw_el.clear()
    pw_el.send_keys(password)
    pw_el.send_keys(Keys.RETURN)

    try:
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.ID, "global-nav-search"))
        )
        print("✅ Logged in successfully.")
    except Exception:
        print("⚠️ Manual login required (captcha/2FA). Complete it manually.")
        WebDriverWait(driver, 180).until(
            EC.presence_of_element_located((By.ID, "global-nav-search"))
        )
        print("✅ Login successful after manual verification.")
