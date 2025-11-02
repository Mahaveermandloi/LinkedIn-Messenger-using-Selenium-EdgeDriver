from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

def open_message_box_on_profile(driver):
    try:
        btn = driver.find_element(By.XPATH, "//button[contains(@aria-label, 'Message')]")
        btn.click()
        return True
    except:
        return False

def send_message_in_dialog(driver, message_text):
    try:
        msg_box = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div.msg-form__contenteditable"))
        )
        msg_box.send_keys(message_text)
        WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button.msg-form__send-button"))
        ).click()
        time.sleep(1)

        # Close dialog
        try:
            close_btn = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((
                    By.XPATH,
                    "//button[contains(@class,'msg-overlay-bubble-header__control')]//*[name()='use' and contains(@href,'#close-small')]/ancestor::button"
                ))
            )
            close_btn.click()
        except:
            print("⚠️ Could not close message dialog.")

        return True
    except Exception as e:
        print("⚠️ Failed to send message:", e)
        return False

