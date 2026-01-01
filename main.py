from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time



chrome_options = Options() 
chrome_options.add_argument("--start-maximized")

service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=chrome_options) 


driver.get("https://www.instagram.com/accounts/login/")
time.sleep(12)




#login process

user_name = WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.NAME, 'username'))

)

pass_word = WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.NAME, 'password'))
)

user_name.send_keys("testinst2026")
pass_word.send_keys("moha4408")

login_button = WebDriverWait(driver, 2).until(
    EC.presence_of_element_located((By.CLASS_NAME, '_aswp'))

)
login_button.click()


search_icon = WebDriverWait(driver, 10).until(
    EC.element_to_be_clickable((By.XPATH, '//*[@aria-label="Recherche"]'))
)
search_icon.click()


search_input = WebDriverWait(driver, 10).until(
    EC.visibility_of_element_located((
        By.XPATH, "//input[@placeholder='Rechercher'] | //div[@contenteditable='true']"
    ))
)

search_input.send_keys("lolo")


first_user = WebDriverWait(driver, 15).until(
    EC.element_to_be_clickable((
        By.XPATH,
        "(//a[contains(@href,'/') and descendant::div[contains(@class,'x1lziwak')]])[1]"
    ))
)
driver.execute_script("arguments[0].click();", first_user)



driver.execute_script("arguments[0].scrollIntoView(true);", first_user)
time.sleep(2)


try:
    follow_button = WebDriverWait(driver, 30).until(
        EC.element_to_be_clickable((
            By.CLASS_NAME,
            "_ap3a._aaco._aacw_aad6._aade"  
        ))
    )
    follow_button.click()
    print("Follow button clicked")
    time.sleep(2)  
except:
    print("Follow button not found or user is already followed")


driver.back()
driver.refresh()
time.sleep(3)  