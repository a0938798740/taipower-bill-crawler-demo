#!/usr/bin/env python
#coding=utf-8

"""
[DEMO VERSION] Configuration Settings
Centralizes runtime configurations for database connections, crawler targets, and system paths.
"""

import os

# --- Logging ---
LogLevel = 'INFO'
LogFile = './log/TPCrawler.log'

# --- Database Configuration ---
# In a real production environment, these should be loaded from 
# environment variables (e.g., os.environ.get('DB_PASSWORD'))
user = 'YOUR_DB_USER'
password = 'YOUR_DB_PASSWORD'
host = '127.0.0.1'
database = 'tpc_electricity_bill'

# --- Message Queue (RabbitMQ) ---
pika_account = 'YOUR_MQ_USER'
pika_password = 'YOUR_MQ_PASSWORD'

# --- Crawler Settings ---
URL = 'https://ebpps2.taipower.com.tw/login'
HeadURL = 'https://ebpps2.taipower.com.tw'

# Path to browser driver (GeckoDriver for Firefox)
executable_path = './geckodriver'

# Default date range settings (can be overridden by task args)
YearDiff = 1911  # Conversion constant for ROC year
