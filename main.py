#!/usr/bin/env python3
"""
Main entry point for the Google Places Crawler
"""

from database import init_db
from crawler import run_crawler
from logger import LOGGER

if __name__ == "__main__":
    LOGGER.info("Initializing database...")
    init_db()
    
    LOGGER.info("Starting crawler...")
    run_crawler()

