import time
from config import EMAIL, PASSWORD, MESSAGE_TEMPLATE, MAX_MESSAGES
from helpers.driver import start_edge_driver
from helpers.linkedin_login import login_linkedin
from helpers.connections import get_connection_profile_links
from helpers.profile import extract_name_from_profile, extract_company_from_profile
from helpers.message import open_message_box_on_profile, send_message_in_dialog
from helpers.excel_log import load_message_log, was_recently_messaged, update_message_log

def send_message_to_profile(driver, profile_url, message_template, df):
    driver.get(profile_url)
    name = extract_name_from_profile(driver)
    company = extract_company_from_profile(driver)

    if was_recently_messaged(df, name, company):
        print(f"⏩ Skipping {name} ({company}) — messaged recently.")
        return False

    if open_message_box_on_profile(driver):
        personalized = message_template.format(name=name)
        success = send_message_in_dialog(driver, personalized)
        if success:
            update_message_log(df, name, company)
            print(f"✅ Message sent to {name} ({company})")
        return success
    else:
        print(f"⚠️ No message button for {name} ({company}).")
        return False

def main():
    df = load_message_log()
    driver = start_edge_driver(headless=False)
    login_linkedin(driver, EMAIL, PASSWORD)

    profiles = get_connection_profile_links(driver, max_links=200)
    for i, profile in enumerate(profiles[:MAX_MESSAGES], 1):
        send_message_to_profile(driver, profile, MESSAGE_TEMPLATE, df)
        print(f"Progress: {i}/{MAX_MESSAGES}")
        time.sleep(2)
    
    print("✅ All done!")
    time.sleep(10)
    driver.quit()

if __name__ == "__main__":
    main()
