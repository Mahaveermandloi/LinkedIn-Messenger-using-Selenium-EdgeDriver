import os
import time
import random
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.microsoft import EdgeChromiumDriverManager
import pandas as pd
from datetime import datetime, timedelta


from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

# ===== Config =====
load_dotenv()  # loads .env if present
EMAIL = os.getenv("LINKEDIN_EMAIL")
PASSWORD = os.getenv("LINKEDIN_PASSWORD")

# Message template — {name} will be replaced with connection's first name
MESSAGE_TEMPLATE = "Hi {name}, hope you're doing well! 👋"

# How many connections to message in one run (reduce to be safe)
MAX_MESSAGES = 10

# Wait time settings
MIN_DELAY = 3
MAX_DELAY = 8

# ===== Helpers =====


def human_sleep(min_s=MIN_DELAY, max_s=MAX_DELAY):
    time.sleep(random.uniform(min_s, max_s))


def start_edge_driver(headless=False):
    """
    Starts Microsoft Edge using a locally installed WebDriver (no download required).
    Update 'edge_driver_path' with your correct msedgedriver.exe path.
    """
    from selenium.webdriver.edge.service import Service as EdgeService
    from selenium.webdriver.edge.options import Options as EdgeOptions

    edge_driver_path = r"C:\Users\ASUS\Downloads\edgedriver_win64\msedgedriver.exe"

    options = EdgeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-blink-features=AutomationControlled")
    if headless:
        options.add_argument("--headless=new")  # optional headless mode

    # Use your local WebDriver (no internet needed)
    service = EdgeService(edge_driver_path)
    driver = webdriver.Edge(service=service, options=options)
    return driver


def login_linkedin(driver, email, password):
    driver.get("https://www.linkedin.com/login")
    wait = WebDriverWait(driver, 15)
    # email
    email_el = wait.until(EC.presence_of_element_located((By.ID, "username")))
    email_el.clear()
    email_el.send_keys(email)
    # password
    pw_el = driver.find_element(By.ID, "password")
    pw_el.clear()
    pw_el.send_keys(password)
    human_sleep(0.5, 1.5)
    pw_el.send_keys(Keys.RETURN)

    # After submitting, LinkedIn may prompt for 2FA/captcha. Wait and let user handle if needed.
    try:
        # wait until avatar/nav is present (login success) or until 30s then assume manual intervention needed
        WebDriverWait(driver, 30).until(
            # search bar exists when logged in
            EC.presence_of_element_located((By.ID, "global-nav-search"))
        )
        print("Logged in successfully.")
    except Exception:
        print("Login may require manual intervention (2FA/captcha). Please complete it within the browser window.")
        # wait longer for user to complete 2FA — if they don't, script will continue and probably fail
        WebDriverWait(driver, 180).until(
            EC.presence_of_element_located((By.ID, "global-nav-search"))
        )
        print("Detected successful login after manual intervention.")


def scroll_to_bottom(driver, pause=1.0, max_scrolls=10):
    """Simple infinite-scroll helper for LinkedIn lists."""
    last_height = driver.execute_script("return document.body.scrollHeight")
    for _ in range(max_scrolls):
        driver.execute_script(
            "window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(pause + random.random())
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height


def get_connection_profile_links(driver, max_links=100):
    """
    Assumes you're on the connections page (https://www.linkedin.com/mynetwork/invite-connect/connections/).
    Returns profile URLs (strings).
    """
    # Navigate to connections page
    driver.get("https://www.linkedin.com/mynetwork/invite-connect/connections/")
    wait = WebDriverWait(driver, 15)
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "main")))
    # Scroll to load connections
    scroll_to_bottom(driver, pause=1.0, max_scrolls=8)
    human_sleep(1, 2)

    profile_links = set()
    # common patterns: connection cards have <a href="/in/..." ...>
    anchors = driver.find_elements(By.XPATH, "//a[contains(@href, '/in/')]")
    for a in anchors:
        href = a.get_attribute("href")
        if href and "linkedin.com/in/" in href:
            profile_links.add(href.split("?")[0])  # strip tracking
            if len(profile_links) >= max_links:
                break
    profile_links = list(profile_links)
    print(
        f"Found {len(profile_links)} connection links (capped at {max_links}).")
    return profile_links


def extract_name_from_profile(driver):
    """Try to extract the person's name from a profile page. Returns first name if possible."""
    wait = WebDriverWait(driver, 8)
    name = None
    try:
        # Common profile name element: <h1>
        name_el = wait.until(
            EC.presence_of_element_located((By.TAG_NAME, "h1")))
        name = name_el.text.strip()
    except Exception:
        # fallback
        try:
            name_meta = driver.find_element(
                By.XPATH, "//meta[@property='og:title']")
            name = name_meta.get_attribute("content").split("•")[0].strip()
        except Exception:
            pass
    if not name:
        return "there"
    # get first name
    first_name = name.split()[0]
    return first_name


def open_message_box_on_profile(driver):
    """Click 'Message' on a profile page. Returns True if message dialog opened."""
    wait = WebDriverWait(driver, 6)
    try:
        # Try a few likely selectors for the Message button
        # 1) button with aria-label containing 'Message'
        btns = driver.find_elements(
            By.XPATH, "//button[contains(translate(@aria-label,'MESSAGE','message'),'message')]")
        for b in btns:
            if b.is_displayed():
                b.click()
                return True
    except Exception:
        pass
    try:
        # 2) a link or button with text 'Message'
        el = driver.find_element(
            By.XPATH, "//button[normalize-space()='Message' or normalize-space()='Message']")
        el.click()
        return True
    except Exception:
        pass
    try:
        # 3) if there's an 'More' dropdown, open it then click Message inside
        more = driver.find_element(
            By.XPATH, "//button[contains(@aria-label,'More actions') or contains(@id,'ember') and contains(., 'More')]")
        more.click()
        human_sleep(0.3, 0.8)
        msg = driver.find_element(
            By.XPATH, "//div//span[text()='Message' or text()='Send message']/ancestor::button")
        msg.click()
        return True
    except Exception:
        pass
    return False


def send_message_in_dialog(driver, message_text):
    try:
        # Wait for message box to appear
        message_box = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "div.msg-form__contenteditable"))
        )

        # Type the message
        message_box.send_keys(message_text)
        time.sleep(1)

        # Find and click the 'Send' button
        send_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, "button.msg-form__send-button"))
        )
        send_button.click()
        time.sleep(2)

        # ✅ Attempt to close message dialog box properly
        try:
            # Method 1: Your button (close-small)
            close_btn = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((
                    By.XPATH,
                    "//button[contains(@class,'msg-overlay-bubble-header__control')]"
                    "//*[name()='use' and contains(@href,'#close-small')]/ancestor::button"
                ))
            )
            close_btn.click()
            print("💬 Message dialog closed successfully (close-small).")

        except Exception:
            try:
                # Method 2: Alternative close button pattern (fallback)
                alt_close = driver.find_element(
                    By.XPATH,
                    "//button[contains(@aria-label, 'Close your conversation') or contains(@aria-label, 'Dismiss')]"
                )
                alt_close.click()
                print("💬 Message dialog closed using fallback aria-label.")
            except Exception:
                try:
                    # Method 3: Minimize if close is unavailable
                    minimize_btn = driver.find_element(
                        By.XPATH, "//button//*[name()='use' and contains(@href,'#minimize-small')]/ancestor::button"
                    )
                    minimize_btn.click()
                    print("💬 Message dialog minimized as fallback.")
                except Exception:
                    print(
                        "⚠️ Could not find any close/minimize button — may already be closed.")

        return True

    except Exception as e:
        print("⚠️ Failed to send message or close dialog:", e)
        return False


MESSAGE_TEMPLATE = "Hello"


def send_message_to_profile(driver, profile_url, message_template, df):
    driver.get(profile_url)
    WebDriverWait(driver, 12).until(
        EC.presence_of_element_located((By.TAG_NAME, "main")))
    human_sleep(1, 2)

    name = extract_name_from_profile(driver)
    company = extract_company_from_profile(driver)

    # Check Excel log
    if was_recently_messaged(df, name, company):
        print(f"⏩ Skipping {name} ({company}) — messaged within 24 hrs.")
        try:
            close_btn = driver.find_element(
                By.XPATH, "//button[contains(@class,'msg-overlay-bubble-header__control')]")
            close_btn.click()
        except:
            pass
        return False

    opened = open_message_box_on_profile(driver)
    if not opened:
        print(f"No message button found on {name} ({company}). Skipping.")
        return False

    human_sleep(0.6, 1.2)
    success = send_message_in_dialog(driver, message_template)
    if success:
        print(f"✅ Sent message to {name} ({company})")
        update_message_log(df, name, company)
    else:
        print(f"⚠️ Failed to send message to {name} ({company})")
    return success


# ===== Main flow =====
def main():
    if not EMAIL or not PASSWORD:
        print("Please set LINKEDIN_EMAIL and LINKEDIN_PASSWORD environment variables or use a .env file.")
        return

    df = load_message_log()
    driver = start_edge_driver(headless=False)
    try:
        login_linkedin(driver, EMAIL, PASSWORD)
        human_sleep(1, 2)
        profiles = get_connection_profile_links(driver, max_links=200)

        to_message = profiles[:MAX_MESSAGES]
        sent = 0
        for profile_url in to_message:
            if sent >= MAX_MESSAGES:
                break
            try:
                ok = send_message_to_profile(
                    driver, profile_url, MESSAGE_TEMPLATE, df)
                if ok:
                    sent += 1
                human_sleep()
                if sent % 5 == 0:
                    human_sleep(8, 16)
            except Exception as e:
                print(f"Exception while messaging {profile_url}: {e}")
                human_sleep(2, 5)
        print(f"Finished. Messages sent: {sent}")
    finally:
        print("Script done. Browser will stay open for inspection for 30s.")
        time.sleep(30)
        driver.quit()


EXCEL_FILE = "linkedin_message_log.xlsx"


def load_message_log():
    """Load or create the Excel tracking file."""
    if not os.path.exists(EXCEL_FILE):
        df = pd.DataFrame(columns=["Name", "Company", "Last_Message_Time"])
        df.to_excel(EXCEL_FILE, index=False)
        return df
    return pd.read_excel(EXCEL_FILE)


def save_message_log(df):
    """Save the tracking DataFrame to Excel."""
    df.to_excel(EXCEL_FILE, index=False)


def was_recently_messaged(df, name, company):
    """Return True if this person/company was messaged within 24 hours."""
    row = df[(df["Name"] == name) & (df["Company"] == company)]
    if row.empty:
        return False
    last_time = pd.to_datetime(row["Last_Message_Time"].values[0])
    if datetime.now() - last_time < timedelta(hours=24):
        return True
    return False


def update_message_log(df, name, company):
    """Add or update a record in the Excel sheet."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    existing = (df["Name"] == name) & (df["Company"] == company)
    if df[existing].empty:
        df.loc[len(df)] = [name, company, now]
    else:
        df.loc[existing, "Last_Message_Time"] = now
    save_message_log(df)


def extract_company_from_profile(driver):
    """Extract current company name from the profile."""
    try:
        company_el = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (By.XPATH, "//span[contains(., '· Full-time') or contains(., '· Part-time')]/preceding::span[1]"))
        )
        company_name = company_el.text.strip()
        return company_name
    except Exception:
        try:
            alt_company_el = driver.find_element(
                By.XPATH, "//a[contains(@href, '/company/')]")
            return alt_company_el.text.strip()
        except Exception:
            return "Unknown"


if __name__ == "__main__":
    main()
