#!/usr/bin/env python
#coding=utf-8

"""
[DEMO VERSION] Customer Info Processor
Normalizes raw scraped text into structured data types (Dates, Integers) for database storage.
Handles common data issues like ROC-era dates (民國年), currency symbols, and full-width characters.
"""

import datetime

def convert_roc_date(roc_date_str):
    """
    Converts ROC date string (e.g., '112年05月01日') to datetime object.
    """
    try:
        # Extract year part (e.g., '112') and convert to AD (2023)
        year_roc = int(roc_date_str[:-7])
        year_ad = str(year_roc + 1911)
        date_str = year_ad + roc_date_str[-7:]
        return datetime.datetime.strptime(date_str, "%Y年%m月%d日")
    except ValueError:
        return None

def clean_currency(value):
    """Removes currency symbols and formatting chars."""
    if not value: return 0
    return value.replace('元', '').replace(',', '').replace('*', '').strip()

def custInfoProcess(custInfo_dict):
    """
    Main processing function to clean dictionary values in-place.
    """
    # 1. Basic cleaning (remove whitespace)
    for key in custInfo_dict:
        if isinstance(custInfo_dict[key], str):
            custInfo_dict[key] = custInfo_dict[key].replace(' ', '').replace('\u3000', '')

    # 2. Date Conversion (ROC to AD)
    date_fields = ['本月抄表日期', '下次抄表日期', '繳費期限', '計費起始日期', '計費截止日期']
    
    # Handle 'Range' string specifically (e.g., "112年01月01日 至 112年02月01日")
    if "用電計費期間" in custInfo_dict:
        try:
            start, end = custInfo_dict["用電計費期間"].split('至')
            custInfo_dict['計費起始日期'] = convert_roc_date(start.strip())
            custInfo_dict['計費截止日期'] = convert_roc_date(end.strip())
            
            # Calculate duration
            if custInfo_dict['計費起始日期'] and custInfo_dict['計費截止日期']:
                duration = (custInfo_dict['計費截止日期'] - custInfo_dict['計費起始日期']).days + 1
                custInfo_dict['本期用電日數'] = duration
        except ValueError:
            pass

    # Convert other standalone date fields
    for key in date_fields:
        if key in custInfo_dict and isinstance(custInfo_dict[key], str):
            custInfo_dict[key] = convert_roc_date(custInfo_dict[key])

    # 3. Numeric/Currency Conversion
    numeric_fields = [
        '應繳總金額', '流動電費', '基本電費', '分攤公共電費', 
        '經常度數', '尖峰度數', '離峰度數'
    ]
    
    for key in numeric_fields:
        if key in custInfo_dict:
            custInfo_dict[key] = clean_currency(custInfo_dict[key])

    # 4. ID Formatting
    if '電號' in custInfo_dict:
        custInfo_dict['電號'] = custInfo_dict['電號'].replace('-', '')

    return custInfo_dict
