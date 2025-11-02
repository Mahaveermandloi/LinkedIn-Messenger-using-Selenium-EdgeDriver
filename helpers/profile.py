from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def extract_name_from_profile(driver):
    try:
        name_el = WebDriverWait(driver, 8).until(EC.presence_of_element_located((By.TAG_NAME, "h1")))
        return name_el.text.strip().split()[0]
    except:
        return "there"

def extract_company_from_profile(driver):
    try:
        company_el = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//span[contains(., '· Full-time') or contains(., '· Part-time')]/preceding::span[1]"))
        )
        return company_el.text.strip()
    except:
        try:
            alt = driver.find_element(By.XPATH, "//a[contains(@href, '/company/')]")
            return alt.text.strip()
        except:
            return "Unknown"
