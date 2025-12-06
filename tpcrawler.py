#!/usr/bin/env python
#coding=utf-8

"""
[DEMO VERSION] Taipower Bill Crawler - Core Logic
Note: This is a simplified version for demonstration purposes. 
Production features like complex error handling, logging, and retry mechanisms have been streamlined.
"""

import time
import logging
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Internal modules (Simplified imports)
import config as conf
from models.TPC_Bills import TPC_Bills
from imgProcess import solve_captcha_pipeline  # Hypothetical wrapper for image processing
from dataParsers import parse_bill_html        # Hypothetical wrapper for HTML parsing

# Database Setup
engine = create_engine(f'mysql+pymysql://{conf.user}:{conf.password}@{conf.host}/{conf.database}')
DBsession = sessionmaker(bind=engine)

def login(driver, account, password):
    """
    Handles the login sequence including CAPTCHA solving.
    """
    driver.get(conf.URL)
    
    # 1. Capture and Solve CAPTCHA
    captcha_element = driver.find_element_by_id("captcha_id")
    captcha_code = solve_captcha_pipeline(driver, captcha_element) # Custom OCR logic

    # 2. Input Credentials
    driver.find_element_by_id("username").send_keys(account)
    driver.find_element_by_id("password").send_keys(password)
    driver.find_element_by_id("code").send_keys(captcha_code)
    
    # 3. Submit
    driver.find_element_by_id("login_btn").click()
    
    # Simple check for success
    return "帳單查詢" in driver.page_source

def process_place(driver, place_id, date_range):
    """
    Navigates to a specific electricity meter (place_id) and crawls bill details.
    """
    # Search for the specific place ID
    search_box = driver.find_element_by_id("search_input")
    search_box.clear()
    search_box.send_keys(place_id + Keys.ENTER)
    
    # Enter History Page
    driver.find_element_by_link_text("歷史資訊").click()
    
    # Iterate through bill list
    bill_rows = driver.find_elements_by_xpath('//table[@id="bill_list"]/tbody/tr')
    
    for row in bill_rows:
        bill_date = row.find_element_by_class_name("bill_date").text
        
        # Date filtering logic
        if not (date_range['start'] <= bill_date <= date_range['end']):
            continue

        # Enter Detail View
        row.find_element_by_tag_name("button").click()
        
        # --- DATA EXTRACTION & STORAGE ---
        try:
            # Parse unstructured HTML into structured data object
            bill_data = parse_bill_html(driver.page_source)
            bill_data.place_id = place_id
            
            # Save to MySQL
            session = DBsession()
            session.merge(bill_data) # Upsert
            session.commit()
            session.close()
            
            print(f"Successfully saved bill: {place_id} - {bill_date}")
            
        except Exception as e:
            logging.error(f"Failed to parse bill {bill_date}: {e}")
        
        # Return to list for next item
        driver.back()

def main_crawler(account, password, target_places, start_date, end_date):
    """
    Main Entry Point
    """
    # Initialize Headless Browser
    driver = webdriver.Firefox(executable_path=conf.driver_path)
    
    try:
        if login(driver, account, password):
            for place in target_places:
                process_place(driver, place, {'start': start_date, 'end': end_date})
        else:
            logging.error("Login failed.")
            
    finally:
        driver.quit()

if __name__ == "__main__":
    # Example usage
    main_crawler("USER123", "PASS123", ["12345678901"], "202301", "202312")
