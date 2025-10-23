from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os
import csv

# === CONFIGURATION ===
START_USN = 1
END_USN = 51
BASE_USN = "1MS23ME"
SAVE_FILE = "MSRIT_Sem4_Results.csv"

# === SETUP ===
options = Options()
options.add_argument("--start-maximized")
options.add_experimental_option("detach", True)  # keeps browser open if needed

service = Service(r"C:\Users\My PC\Downloads\chromedriver-win64\chromedriver-win64\chromedriver.exe")
driver = webdriver.Chrome(service=service, options=options)

wait = WebDriverWait(driver, 6)

# === CSV INITIALIZATION ===
header = ["USN", "Name", "Credits Registered", "Credits Earned", "SGPA", "CGPA", "Status"]
if not os.path.exists(SAVE_FILE):
    with open(SAVE_FILE, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(header)

# === MAIN WORKFLOW ===
driver.get("https://exam.msrit.edu")
time.sleep(3)
print("\n➡️ Please manually enter captcha in browser, then press ENTER here...")
input()

for i in range(START_USN, END_USN + 1):
    usn = f"{BASE_USN}{str(i).zfill(3)}"
    print(f"\nProcessing {usn}...")

    try:
        # --- Enter USN ---
        usn_box = wait.until(EC.presence_of_element_located((By.ID, "usn")))
        usn_box.clear()
        usn_box.send_keys(usn)

        # --- Submit ---
        driver.find_element(By.XPATH, "//input[@type='submit' and @class='buttongo']").click()

        # === Check for 'USN not found' message ===
        time.sleep(1)
        if "Oops!!! your USN could not be found" in driver.page_source:
            print(f"❌ {usn} - Not Found in Database")

            # Write a Not Found record
            with open(SAVE_FILE, "a", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow([usn, "Not Found", "-", "-", "-", "-", "Not Found"])

            # Go back once to main USN/captcha page (captcha remains same)
            driver.back()
            time.sleep(2)
            continue

        # --- Click on 'View Results' for Semester 4 ---
        sem4_button = wait.until(EC.element_to_be_clickable((
            By.XPATH, "//h3[contains(text(),'Even May 2025')]/ancestor::div[contains(@class,'cn-card')]//input[@value='View Results']"
        )))
        sem4_button.click()

        # --- Wait for result details ---
        wait.until(EC.presence_of_element_located((By.XPATH, "//div[contains(@class,'credits-sec1')]")))

        # === Extract Details ===
        name = driver.find_element(By.XPATH, "//div[contains(@class,'stu-data1')]/h3").text.strip()
        credits_registered = driver.find_element(By.XPATH, "//div[contains(@class,'credits-sec1')]/p").text.strip()
        credits_earned = driver.find_element(By.XPATH, "//div[contains(@class,'credits-sec2')]/p").text.strip()
        sgpa = driver.find_element(By.XPATH, "//div[contains(@class,'credits-sec3')]/p").text.strip()
        cgpa = driver.find_element(By.XPATH, "//div[contains(@class,'credits-sec4')]/p").text.strip()

        # === Write to CSV ===
        with open(SAVE_FILE, "a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow([usn, name, credits_registered, credits_earned, sgpa, cgpa, "Success"])

        print(f"✅ {usn} | {name} | SGPA: {sgpa} | CGPA: {cgpa}")

        # --- Go back twice (preserve captcha) ---
        driver.back()
        time.sleep(1)
        driver.back()
        time.sleep(1.5)

    except Exception as e:
        print(f"⚠️ Error for {usn}: {e}")
        try:
            driver.back()
            driver.back()
        except:
            driver.get("https://exam.msrit.edu")
            print("⚠️ Please re-enter captcha manually if needed.")
            input("Press ENTER after captcha entry...")
        continue

driver.quit()
print(f"\n✅ All results saved successfully in: {SAVE_FILE}")
