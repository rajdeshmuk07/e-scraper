# scraper.py - FINAL CORRECTED VERSION

import os
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime
from urllib.parse import urljoin
import time
from selenium.common.exceptions import TimeoutException 

class DelhiCourtsScraper:
    """
    A robust, fully automated scraper for the New Delhi District Courts website using Selenium.
    This version runs with a visible browser for easy debugging.
    """
    BASE_URL = "https://newdelhi.dcourts.gov.in/cause-list-%e2%81%84-daily-board/"

    def __init__(self):
        """Initializes the Selenium WebDriver."""
        try:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            driver_path = os.path.join(script_dir, 'chromedriver.exe')
            
            if not os.path.exists(driver_path):
                raise FileNotFoundError(f"ChromeDriver not found at: {driver_path}. Please download the correct version for your Chrome browser and place it here.")

            service = Service(executable_path=driver_path)
            options = webdriver.ChromeOptions()
            
            # A browser window will open so you can see the process.
            # options.add_argument('--headless') 
            
            options.add_argument('--log-level=3')
            self.driver = webdriver.Chrome(service=service, options=options)
            self.wait = WebDriverWait(self.driver, 20)
            print("✅ Selenium WebDriver initialized successfully.")
        except Exception as e:
            raise Exception(f"WebDriver initialization failed: {e}")

    def close(self):
        if self.driver:
            self.driver.quit()

    def _download_pdf(self, pdf_url, filename):
        """Downloads a single PDF file."""
        try:
            print(f"📥 Downloading: {filename}")
            response = requests.get(pdf_url, stream=True, timeout=60, headers={'User-Agent': 'Mozilla/5.0'})
            response.raise_for_status()

            downloads_dir = os.path.join(os.path.dirname(__file__), 'downloads')
            os.makedirs(downloads_dir, exist_ok=True)
            filepath = os.path.join(downloads_dir, filename)

            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            print(f"✅ Successfully saved: {filename}")
            return filepath
        except requests.exceptions.RequestException as e:
            print(f"❌ Download failed for {filename}: {e}")
            return None

    def fetch_all_cause_lists(self, date_str):
        """
        Finds and downloads all cause list PDFs for a specific date using Selenium.
        """
        results = {'status': 'error', 'message': 'Scraping could not be completed.'}
        
        try:
            # --- THIS IS THE FIX ---
            # Corrected '%Y-m-%d' to '%Y-%m-%d'
            target_date = datetime.strptime(date_str, '%Y-%m-%d').strftime('%d-%m-%Y')
            print(f"🔍 Navigating to page and searching for date: {target_date}")
            
            self.driver.get(self.BASE_URL)
            
            content_area = self.wait.until(EC.presence_of_element_located((By.CLASS_NAME, 'post-entry')))
            print("✅ Main content area found.")

            xpath_selector = f".//strong[contains(text(), 'Cause list Date : {target_date}')]"
            date_tag = content_area.find_element(By.XPATH, xpath_selector)
            
            link_container = date_tag.find_element(By.XPATH, "./parent::p/following-sibling::div")
            print(f"✅ Found matching section for date {target_date}.")
            
            pdf_links = link_container.find_elements(By.TAG_NAME, 'a')
            
            if not pdf_links:
                results['message'] = "Found the date, but no PDF links were associated with it."
                return results

            downloaded_files = []
            for link in pdf_links:
                href = link.get_attribute('href')
                if href and href.lower().endswith('.pdf'):
                    full_pdf_url = urljoin(self.BASE_URL, href)
                    filename_text = link.text.strip().replace(' ', '_').replace('.', '')
                    filename = f"{target_date}_{filename_text}.pdf"
                    local_path = self._download_pdf(full_pdf_url, filename)
                    if local_path:
                        downloaded_files.append(os.path.basename(local_path))
            
            if downloaded_files:
                results['status'] = 'success'
                results['message'] = f"Successfully downloaded {len(downloaded_files)} cause list(s)."
                results['downloaded_files'] = downloaded_files
            else:
                results['message'] = "Found PDF links, but failed to download any files."

        except TimeoutException:
            results['message'] = f"CRITICAL: Could not find the cause list for '{target_date}'. The website has no entry for this day. Please try another date."
        except Exception as e:
            results['message'] = f"An unexpected error occurred: {e}"
        finally:
            self.close()
        
        return results