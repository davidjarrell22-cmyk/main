#!/usr/bin/env python3
"""
School Portal Grade Downloader

This script automates logging into a school portal and downloading grade reports.
Credentials should be stored in environment variables for security.
"""

import os
import time
import json
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Load environment variables from .env file
load_dotenv()


class SchoolPortalDownloader:
    """Handles login and downloading of grades from school portal"""

    def __init__(self, config_path="config.json"):
        """Initialize the downloader with configuration"""
        self.config = self._load_config(config_path)
        self.driver = None
        self.download_dir = Path(self.config.get("download_directory", "./downloads"))
        self.download_dir.mkdir(exist_ok=True)

    def _load_config(self, config_path):
        """Load configuration from JSON file"""
        if not Path(config_path).exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        with open(config_path, 'r') as f:
            return json.load(f)

    def _setup_driver(self):
        """Set up Chrome WebDriver with appropriate options"""
        chrome_options = Options()

        # Set download directory
        prefs = {
            "download.default_directory": str(self.download_dir.absolute()),
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": True
        }
        chrome_options.add_experimental_option("prefs", prefs)

        # Add headless option if configured
        if self.config.get("headless", False):
            chrome_options.add_argument("--headless")

        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")

        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.implicitly_wait(10)

    def login(self, username, password):
        """Log into the school portal"""
        print(f"Navigating to {self.config['portal_url']}...")
        self.driver.get(self.config['portal_url'])

        try:
            # Wait for login page to load
            wait = WebDriverWait(self.driver, 20)

            # Find and fill username field
            print("Entering username...")
            username_field = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, self.config['selectors']['username']))
            )
            username_field.clear()
            username_field.send_keys(username)

            # Find and fill password field
            print("Entering password...")
            password_field = self.driver.find_element(By.CSS_SELECTOR, self.config['selectors']['password'])
            password_field.clear()
            password_field.send_keys(password)

            # Click login button
            print("Clicking login button...")
            login_button = self.driver.find_element(By.CSS_SELECTOR, self.config['selectors']['login_button'])
            login_button.click()

            # Wait for redirect after login
            time.sleep(3)

            # Check if login was successful
            if self.config.get('selectors', {}).get('login_success_indicator'):
                wait.until(
                    EC.presence_of_element_located(
                        (By.CSS_SELECTOR, self.config['selectors']['login_success_indicator'])
                    )
                )

            print("Login successful!")
            return True

        except TimeoutException:
            print("Error: Login page elements not found. Check your selectors in config.json")
            return False
        except NoSuchElementException as e:
            print(f"Error: Could not find element - {e}")
            return False

    def navigate_to_grades(self):
        """Navigate to the grades section"""
        # Skip navigation if neither grades_url nor grades_link is configured
        if not self.config.get('grades_url') and not self.config.get('selectors', {}).get('grades_link'):
            print("Already on grades page (no navigation needed)")
            return True

        print("Navigating to grades page...")

        try:
            wait = WebDriverWait(self.driver, 20)

            # Navigate to grades page if URL is provided
            if self.config.get('grades_url'):
                self.driver.get(self.config['grades_url'])
            elif self.config.get('selectors', {}).get('grades_link'):
                # Click on grades link if selector is provided
                grades_link = wait.until(
                    EC.element_to_be_clickable(
                        (By.CSS_SELECTOR, self.config['selectors']['grades_link'])
                    )
                )
                grades_link.click()

            time.sleep(2)
            print("Grades page loaded!")
            return True

        except (TimeoutException, NoSuchElementException) as e:
            print(f"Error navigating to grades: {e}")
            return False

    def download_grades(self):
        """Download the grades report"""
        print("Attempting to download grades...")

        try:
            wait = WebDriverWait(self.driver, 20)

            # Click download button
            download_button = wait.until(
                EC.element_to_be_clickable(
                    (By.CSS_SELECTOR, self.config['selectors']['download_button'])
                )
            )
            download_button.click()

            print("Download initiated...")

            # Wait for download to complete
            time.sleep(5)

            # Check if file was downloaded
            downloads = list(self.download_dir.glob("*"))
            if downloads:
                latest_file = max(downloads, key=lambda p: p.stat().st_mtime)
                print(f"Grade report downloaded: {latest_file}")
                return str(latest_file)
            else:
                print("Warning: No files found in download directory")
                return None

        except (TimeoutException, NoSuchElementException) as e:
            print(f"Error downloading grades: {e}")
            return None

    def get_grades_text(self):
        """Extract grades as text from the page"""
        print("Extracting grades from page...")

        try:
            if self.config.get('selectors', {}).get('grades_container'):
                grades_element = self.driver.find_element(
                    By.CSS_SELECTOR,
                    self.config['selectors']['grades_container']
                )
                grades_text = grades_element.text

                # Save to file
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_file = self.download_dir / f"grades_{timestamp}.txt"

                with open(output_file, 'w') as f:
                    f.write(f"Grades Downloaded: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write("=" * 50 + "\n\n")
                    f.write(grades_text)

                print(f"Grades saved to: {output_file}")
                return str(output_file)
            else:
                print("No grades container selector configured")
                return None

        except NoSuchElementException as e:
            print(f"Error extracting grades: {e}")
            return None

    def take_screenshot(self, filename=None):
        """Take a screenshot of the current page"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = self.download_dir / f"screenshot_{timestamp}.png"

        self.driver.save_screenshot(str(filename))
        print(f"Screenshot saved: {filename}")
        return str(filename)

    def close(self):
        """Close the browser"""
        if self.driver:
            self.driver.quit()
            print("Browser closed")

    def run(self):
        """Main execution flow"""
        # Get credentials from environment variables
        username = os.getenv("SCHOOL_USERNAME")
        password = os.getenv("SCHOOL_PASSWORD")

        if not username or not password:
            print("Error: SCHOOL_USERNAME and SCHOOL_PASSWORD environment variables must be set")
            return False

        try:
            # Setup browser
            print("Setting up browser...")
            self._setup_driver()

            # Login
            if not self.login(username, password):
                print("Login failed!")
                return False

            # Navigate to grades
            if not self.navigate_to_grades():
                print("Failed to navigate to grades!")
                return False

            # Take screenshot
            self.take_screenshot()

            # Try to download grades file if download button is configured
            if self.config.get('selectors', {}).get('download_button'):
                downloaded_file = self.download_grades()

            # Also extract grades as text if container is configured
            if self.config.get('selectors', {}).get('grades_container'):
                text_file = self.get_grades_text()

            print("\nGrade download completed successfully!")
            return True

        except Exception as e:
            print(f"An error occurred: {e}")
            import traceback
            traceback.print_exc()
            return False

        finally:
            self.close()


def main():
    """Main entry point"""
    print("=" * 60)
    print("School Portal Grade Downloader")
    print("=" * 60)
    print()

    try:
        downloader = SchoolPortalDownloader("config.json")
        success = downloader.run()

        if success:
            print("\n✓ Grades downloaded successfully!")
            return 0
        else:
            print("\n✗ Failed to download grades")
            return 1

    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("\nPlease create a config.json file. See config.example.json for template.")
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())
