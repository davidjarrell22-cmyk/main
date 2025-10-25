# School Portal Grade Downloader

An automated script to log into your school portal and download your grades. This tool uses Selenium WebDriver to automate browser interactions.

## Features

- Automated login to school portal
- Navigate to grades section
- Download grade reports as files
- Extract grades as text
- Take screenshots for verification
- Secure credential management using environment variables
- Configurable for different school portal systems

## Prerequisites

- Python 3.7 or higher
- Chrome browser installed
- ChromeDriver (will be managed by Selenium)

## Installation

1. **Clone or download this repository**

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up configuration file**
   ```bash
   cp config.example.json config.json
   ```

   Edit `config.json` and customize it for your school portal:
   - `portal_url`: Your school's login page URL
   - `grades_url`: Direct URL to grades (optional)
   - `selectors`: CSS selectors for page elements (see Configuration section)

4. **Set up credentials**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your credentials:
   ```
   SCHOOL_USERNAME=your_student_id
   SCHOOL_PASSWORD=your_password
   ```

   **⚠️ Important**: Never commit your `.env` file to version control!

## Configuration

The `config.json` file needs to be customized for your specific school portal. Here's how to find the right values:

### Finding CSS Selectors

1. Open your school portal in Chrome
2. Right-click on the element (username field, password field, etc.)
3. Select "Inspect" or "Inspect Element"
4. In the DevTools, right-click the highlighted HTML element
5. Choose "Copy" → "Copy selector"

### Configuration Fields

- **portal_url**: The URL of your school's login page
- **grades_url**: Direct URL to the grades page (optional, can use grades_link instead)
- **download_directory**: Where to save downloaded files (default: `./downloads`)
- **headless**: Run browser in background without visible window (default: `false`)

### Selectors

- **username**: CSS selector for the username/student ID input field
- **password**: CSS selector for the password input field
- **login_button**: CSS selector for the login submit button
- **login_success_indicator**: Element that appears after successful login
- **grades_link**: Link to click to navigate to grades (if not using direct URL)
- **grades_container**: Container element with grade information
- **download_button**: Button to download grades as a file

### Example Configuration

```json
{
  "portal_url": "https://portal.myschool.edu/login",
  "grades_url": "https://portal.myschool.edu/student/grades",
  "download_directory": "./downloads",
  "headless": false,
  "selectors": {
    "username": "#studentId",
    "password": "#password",
    "login_button": "button.login-btn",
    "login_success_indicator": ".student-dashboard",
    "grades_container": ".grades-table",
    "download_button": "button#export-grades"
  }
}
```

## Usage

### Basic Usage

```bash
python download_grades.py
```

The script will:
1. Read credentials from environment variables
2. Open a Chrome browser
3. Navigate to your school portal
4. Log in with your credentials
5. Navigate to the grades page
6. Download grade reports
7. Save grades as text
8. Take a screenshot
9. Save everything to the `downloads/` directory

### Using with .env file

If you're using a `.env` file, you can load it automatically:

```python
from dotenv import load_dotenv
load_dotenv()
```

Or load it before running the script:

```bash
# On Linux/Mac
export $(cat .env | xargs) && python download_grades.py

# On Windows (PowerShell)
Get-Content .env | ForEach-Object { $var = $_.Split('='); [System.Environment]::SetEnvironmentVariable($var[0], $var[1]) }
python download_grades.py
```

### Running in Headless Mode

Edit `config.json` and set `"headless": true` to run the browser in the background without opening a visible window.

## Troubleshooting

### Login fails or elements not found

- Check that your CSS selectors in `config.json` are correct
- Use Chrome DevTools to inspect the page and verify selectors
- Try running with `"headless": false` to see what's happening
- Check if your school portal has changed its layout

### ChromeDriver errors

The script uses Selenium's built-in ChromeDriver management. If you encounter issues:
- Make sure Chrome browser is installed
- Update Selenium: `pip install --upgrade selenium`

### Download not working

- Verify the `download_button` selector is correct
- Check if your portal requires additional steps before downloading
- Look in the `downloads/` directory for any partial downloads
- Some portals may require clicking through multiple pages

### Environment variables not loading

Make sure you're setting the environment variables before running the script:

```bash
# Linux/Mac
export SCHOOL_USERNAME="your_username"
export SCHOOL_PASSWORD="your_password"
python download_grades.py

# Windows (Command Prompt)
set SCHOOL_USERNAME=your_username
set SCHOOL_PASSWORD=your_password
python download_grades.py
```

## Security Best Practices

1. **Never commit credentials**: The `.env` file is in `.gitignore` - keep it that way
2. **Use environment variables**: Don't hardcode credentials in scripts
3. **Restrict file permissions**: On Linux/Mac, run `chmod 600 .env`
4. **Keep credentials secure**: Don't share your `.env` file
5. **Use school-provided credentials only**: Only use this with your own account

## Output

The script creates a `downloads/` directory containing:
- Downloaded grade reports (PDF, CSV, etc., depending on your portal)
- Text files with extracted grade information
- Screenshots of the grades page

Files are timestamped for easy organization.

## Customization

The script can be easily customized:

- Modify `download_grades.py` to add custom logic
- Add new methods to the `SchoolPortalDownloader` class
- Extend selectors in `config.json` for additional elements
- Add error handling for specific portal behaviors

## Common School Portal Systems

This script can work with many portal systems. You just need to configure the selectors appropriately. Common systems include:

- Canvas
- Blackboard
- PowerSchool
- Infinite Campus
- Schoology
- Custom school portals

Each requires its own `config.json` settings.

## License

This is a personal automation tool. Use responsibly and in accordance with your school's acceptable use policies.

## Disclaimer

This tool is for personal use only. Make sure you have permission to automate access to your school portal. Always comply with your school's terms of service and acceptable use policies.
