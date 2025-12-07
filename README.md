# Taipower Bill Crawler Demo

This repository contains a demonstration of a system I built to automate the collection and processing of electricity bill data from the Taipower online portal.

> **Note on Confidentiality:** The original production version was used within an energy management company and is not public due to a Non-Disclosure Agreement (NDA). This demo focuses on the system's architecture and coding style. All sensitive information (credentials, endpoints, client data) has been removed.

💡 See also: For a cleaner, modularized version of the crawling infrastructure used in my later projects,
please check out my [Selenium Crawler Engine](https://github.com/a0938798740/Selenium-Crawler-Engine) repository.
It demonstrates my approach to refactoring legacy code into a maintainable object-oriented architecture.

## Overview

The goal of this system is to:

*   Log into a web-based electricity billing portal on behalf of multiple clients.
*   Bypass graphical CAPTCHA challenges using a custom image processing pipeline.
*   Retrieve historical billing and electricity consumption records for each account.
*   Normalize and convert raw data into a structured format suitable for database storage and analysis.

## Key Features & Technologies

This project showcases a range of data engineering and automation skills:

*   **Scalable, Automated Crawling**: Uses **Selenium Webdriver** for browser automation, orchestrated within a producer-consumer architecture powered by **RabbitMQ (Pika)** and **Python's Multiprocessing** module (`mp.py`) to handle high-volume, concurrent scraping tasks.
*   **Advanced CAPTCHA Solving**: Implements a multi-step image processing pipeline (`imgProcess.py`, `picTostr.py`) that:
    1.  Crops the CAPTCHA from the page screenshot.
    2.  Converts the image to grayscale and applies a binary threshold.
    3.  Removes noise and artifacts using a custom de-noising algorithm (`dePoint`).
    4.  Performs Optical Character Recognition (OCR) using **Tesseract** to extract the text.
*   **Robust Data Handling**: Employs **SQLAlchemy** as an ORM to map scraped data to a **MySQL** database schema. This includes handling data normalization (`custInfoProcess.py`) and managing complex table relationships.
*   **Modular & Configurable Design**: Logic is separated into distinct modules (crawling, image processing, data parsing, messaging). A central `config.py` file manages runtime parameters like URLs and paths, promoting maintainability.

## System Architecture (How It Works)

The data pipeline operates in a continuous, distributed loop:

1.  **Task Generation**: A master script (`MPCollector.py`) queries a database for accounts needing updates and publishes crawling jobs (account info, date range) to a RabbitMQ message queue.
2.  **Task Consumption**: Multiple worker processes (`mp.py`) listen to the queue for new jobs.
3.  **Execution**: Upon receiving a job, a worker spawns a `tpcrawler.py` instance, which launches a headless browser.
4.  **Authentication & Scraping**: The crawler automates the login sequence, including executing the CAPTCHA-solving pipeline. It then navigates the portal to extract billing data.
5.  **Data Storage**: The raw data is cleaned, normalized, and persisted to a central MySQL database using SQLAlchemy models.
6.  **Acknowledgement**: Once the task is complete, the worker sends an acknowledgement (`ack`) to the RabbitMQ queue, removing the job.

## Core Components

*   `tpcrawler.py`: The main crawler logic handling the browser session, login flow, CAPTCHA pipeline, navigation, and data scraping.
*   `mp.py`: The multiprocessing worker manager that consumes tasks from RabbitMQ and manages the lifecycle of crawler processes.
*   `imgProcess.py` & `picTostr.py`: Utilities for the CAPTCHA-solving pipeline, including image cropping, filtering, noise removal, and OCR execution.
*   `custInfoProcess.py`: Data processing module for cleaning, parsing, and normalizing raw text scraped from the portal into a structured format.
*   `config.py`: Centralized configuration for URLs, database connections, and file paths. **(Credentials are redacted in this demo)**.
*   `MPCollector.py` & `publisher.py`: Scripts responsible for creating and publishing crawling jobs to the message queue.

## Application in Biomedical Research

The skills and architecture demonstrated in this project are directly transferable to challenges in biomedical informatics and digital health:

*   **Clinical Data Pipelines**: The architecture can be adapted to build secure, scalable systems for collecting data from various sources, such as Electronic Health Records (EHR), lab portals, or public health databases.
*   **Real-time Monitoring**: The experience with real-time control and data systems is applicable to projects involving physiological data from wearable sensors or medical devices.
*   **Data-Driven Insights**: The core process—extracting raw data, structuring it, and preparing it for analysis—is fundamental for any research involving large datasets, from genomics to clinical trial data.
