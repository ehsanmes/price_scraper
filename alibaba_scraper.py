import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

def scrape_alibaba_tours():
    # --- تنظیمات درایور کروم برای اجرا در سرور (Headless) ---
    options = webdriver.ChromeOptions()
    options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    
    service = ChromeService(executable_path=ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    
    print("درایور کروم با موفقیت راه‌اندازی شد...")
    
    try:
        # ۱. باز کردن صفحه اصلی علی‌بابا
        driver.get("https://www.alibaba.ir/")
        print("صفحه اصلی علی‌بابا باز شد.")

        # ۲. کلیک روی تب "تور" (حدس بر اساس HTML قبلی)
        tour_tab = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//a[contains(@href, '/tour')]"))
        )
        tour_tab.click()
        print("روی تب 'تور' کلیک شد.")
        time.sleep(2) 

        # --- بخش حدسی (باید سلکتورها را چک کنید) ---
        # ۳. وارد کردن مبدا: تهران
        # (ID واقعی را با Inspect Element پیدا کنید)
        origin_input = driver.find_element(By.ID, "origin") 
        origin_input.send_keys("تهران")
        time.sleep(1)
        driver.find_element(By.XPATH, "//li[contains(text(), 'تهران')]").click()
        print("مبدا: تهران انتخاب شد.")

        # ۴. وارد کردن مقصد: دبی
        # (ID واقعی را با Inspect Element پیدا کنید)
        dest_input = driver.find_element(By.ID, "destination") 
        dest_input.send_keys("دبی")
        time.sleep(1)
        driver.find_element(By.XPATH, "//li[contains(text(), 'دبی')]").click() 
        print("مقصد: دبی انتخاب شد.")

        # ۵. انتخاب تاریخ (این بخش بسیار حدسی است و نیاز به بازبینی شما دارد)
        driver.find_element(By.ID, "departure-date-input").click() 
        time.sleep(1)
        driver.find_element(By.XPATH, "//div[contains(@data-month-name,'آذر')]//div[text()='1']").click()
        driver.find_element(By.XPATH, "//div[contains(@data-month-name,'آذر')]//div[text()='7']").click()
        print("تاریخ (۱ تا ۷ آذر) انتخاب شد.")
        
        # ۶. کلیک روی دکمه جستجو
        # (کلاس یا ID واقعی دکمه جستجو را پیدا کنید)
        driver.find_element(By.CSS_SELECTOR, "button.search-button").click() 
        print("جستجو انجام شد. منتظر بارگذاری نتایج...")
        
        # --- بخش واقعی (بر اساس HTML که فرستادید) ---
        
        # ۷. منتظر می‌مانیم تا اولین کارت هتل لود شود
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div.tour-plp-available-card"))
        )
        print("نتایج بارگذاری شدند. در حال استخراج...")

        # ۸. پیدا کردن تمام کارت‌های هتل
        hotel_cards = driver.find_elements(By.CSS_SELECTOR, "div.tour-plp-available-card")
        
        results = []
        print(f"تعداد {len(hotel_cards)} کارت هتل پیدا شد.")

        for card in hotel_cards:
            try:
                # ۹. استخراج نام هتل (بر اساس HTML شما)
                hotel_name = card.find_element(By.CSS_SELECTOR, "span.text-headline-md").text
                
                # ۱۰. استخراج قیمت (بر اساس HTML شما)
                price = card.find_element(By.CSS_SELECTOR, "strong.text-display-sm").text
                
                results.append({"hotel_name": hotel_name, "price": price})
                print(f"هتل: {hotel_name} | قیمت: {price}")
                
            except Exception as e:
                print(f"خطا در استخراج یک کارت: {e}")
        
        print(f"تعداد {len(results)} مورد با موفقیت استخراج شد.")

        # ۱۱. ذخیره نتایج در فایل CSV
        df = pd.DataFrame(results)
        df.to_csv("alibaba_tour_prices.csv", index=False, encoding='utf-8-sig')
        print("نتایج در alibaba_tour_prices.csv ذخیره شد.")

    except Exception as e:
        print(f"یک خطای کلی رخ داد: {e}")
    finally:
        driver.quit()
        print("مرورگر بسته شد.")

if __name__ == "__main__":
    scrape_alibaba_tours()
