# ⚖️ eCourts Cause List Scraper + Dashboard

A complete Python application that fetches district court cause lists from [districts.ecourts.gov.in](https://districts.ecourts.gov.in), saves them as PDFs, and provides a web-based dashboard for viewing and managing downloads.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/flask-3.0.0-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## 🌟 Features

- **🔍 Automatic PDF Detection**: Intelligently finds and downloads cause list PDFs from district court websites
- **🌐 Web Dashboard**: Clean, responsive Bootstrap 5 interface for easy interaction
- **💾 SQLite Database**: Persistent storage of all downloaded cause lists with metadata
- **📊 Records Management**: View, search, and download previously fetched cause lists
- **⌨️ CLI Mode**: Command-line interface for automation and scripting
- **📁 Organized Storage**: Automatic file organization in structured folders
- **⚡ AJAX Updates**: Real-time updates without page reloads
- **🛡️ Error Handling**: Robust error handling for network issues and invalid inputs

## 📂 Project Structure

```
ecourts_scraper/
│
├── app.py                  # Flask web server
├── scraper.py              # Core scraping logic
├── database.py             # SQLite database operations
├── cli.py                  # Command-line interface
├── templates/
│   ├── layout.html         # Base HTML template
│   └── index.html          # Main dashboard page
├── static/
│   └── style.css           # Custom CSS styling
├── data/                   # Downloaded PDFs (auto-created)
├── results.json            # JSON output file (auto-created)
├── ecourts.db              # SQLite database (auto-created)
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone or download this repository**

```bash
git clone <repository-url>
cd ecourts_scraper
```

2. **Install dependencies**

```bash
pip install -r requirements.txt
```

3. **Run the application**

```bash
python app.py
```

4. **Open your browser**

Navigate to: `http://127.0.0.1:5000`

## 📖 Usage

### 🌐 Web Dashboard Mode

1. Start the Flask server:
   ```bash
   python app.py
   ```

2. Open `http://127.0.0.1:5000` in your browser

3. Enter district name (e.g., `delhi`, `mumbai`, `bangalore`)

4. Select date (defaults to today)

5. Click "Fetch Cause List"

6. View and download PDFs directly from the dashboard

7. Browse previously downloaded cause lists in the table below

### ⌨️ Command Line Interface (CLI)

The CLI provides quick access to scraping functionality:

**Basic usage:**
```bash
python cli.py --district delhi --today
```

**Fetch for a specific date:**
```bash
python cli.py --district mumbai --date 2025-10-15
```

**Fetch for tomorrow:**
```bash
python cli.py --district bangalore --tomorrow
```

**Skip database storage:**
```bash
python cli.py --district delhi --today --no-db
```

**Verbose output:**
```bash
python cli.py --district kolkata --today --verbose
```

**CLI Arguments:**

| Argument | Description | Example |
|----------|-------------|---------|
| `--district` | District name (required) | `--district delhi` |
| `--today` | Use today's date (default) | `--today` |
| `--tomorrow` | Use tomorrow's date | `--tomorrow` |
| `--date` | Specific date (YYYY-MM-DD) | `--date 2025-10-15` |
| `--causelist` | Fetch cause list (default) | `--causelist` |
| `--no-db` | Skip database storage | `--no-db` |
| `--output` | Output JSON file | `--output results.json` |
| `--verbose` | Verbose output | `-v` or `--verbose` |

## 🧩 Components

### 1. **app.py** - Flask Web Server
- Handles HTTP requests and responses
- Serves the dashboard interface
- Provides REST API endpoints
- Manages file downloads

### 2. **scraper.py** - Core Scraping Logic
- Fetches cause list pages from eCourts
- Extracts PDF links using BeautifulSoup
- Downloads PDFs with error handling
- Saves results to JSON

### 3. **database.py** - SQLite Operations
- Creates and manages database schema
- Stores cause list metadata
- Provides search and filtering
- Generates statistics

### 4. **cli.py** - Command Line Interface
- Provides terminal-based access
- Supports various date options
- Includes verbose mode for debugging
- Returns proper exit codes

## 📡 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main dashboard page |
| `/fetch` | POST | Fetch cause list for district |
| `/records` | GET | Get all downloaded records |
| `/search` | GET | Search records by district |
| `/download/<filename>` | GET | Download a specific PDF |

## 💡 Examples

### Example 1: Fetch Delhi Court Cause List
```bash
python cli.py --district delhi --today
```

### Example 2: Fetch Multiple Districts
```bash
python cli.py --district mumbai --today
python cli.py --district bangalore --today
python cli.py --district kolkata --today
```

### Example 3: Using the Web Interface
1. Start server: `python app.py`
2. Visit: `http://127.0.0.1:5000`
3. Enter district: `delhi`
4. Click "Fetch Cause List"
5. Download PDFs from the results section

## 🗄️ Database Schema

```sql
CREATE TABLE cause_lists (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    district TEXT NOT NULL,
    date TEXT NOT NULL,
    file_path TEXT NOT NULL,
    url TEXT,
    file_size INTEGER,
    downloaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 📊 Output Files

### results.json
Contains all scraping results in JSON format:
```json
[
  {
    "status": "success",
    "district": "delhi",
    "date": "2025-10-14",
    "timestamp": "2025-10-14T10:30:00",
    "pdfs": [
      {
        "file_path": "delhi_2025-10-14_1.pdf",
        "url": "https://...",
        "file_size": 245760
      }
    ],
    "errors": []
  }
]
```

## 🛡️ Error Handling

The application handles various error scenarios:

- **Network timeouts**: 30-second timeout with retry logic
- **Invalid districts**: Clear error messages for non-existent districts
- **Missing PDFs**: Graceful handling when no PDFs are found
- **File system errors**: Automatic directory creation
- **Database errors**: Transaction rollback and error reporting

## 🎨 Customization

### Change Port
Edit `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=8080)
```

### Modify Timeout
Edit `scraper.py`:
```python
TIMEOUT = 60  # Change from 30 to 60 seconds
```

### Custom Data Directory
Edit `scraper.py`:
```python
os.makedirs('custom_data', exist_ok=True)
```

## ⚠️ Important Notes

- This tool is for educational and personal use only
- Respect the eCourts website's terms of service
- Avoid excessive requests that may overload servers
- PDF availability depends on the district court's website
- Not all districts may have online cause lists available

## 🐛 Troubleshooting

**Issue**: PDFs not downloading
- **Solution**: Check if the district name is correct and the website is accessible

**Issue**: Database locked error
- **Solution**: Close any other connections to the database file

**Issue**: Port 5000 already in use
- **Solution**: Change the port in `app.py` or stop the conflicting service

**Issue**: Module not found errors
- **Solution**: Run `pip install -r requirements.txt` again

## 📝 Future Enhancements

Possible features for future versions:
- [ ] Multi-district batch download
- [ ] PDF text extraction and search
- [ ] Export to Excel/CSV
- [ ] Docker containerization
- [ ] Automated testing suite
- [ ] REST API documentation

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📜 License

This project is licensed under the MIT License.

## 👨‍💻 Author

Created as a comprehensive solution for accessing district court cause lists.

## 📺 Demo

**Submission Note**: Upload to GitHub and share demo video link showing:
1. Starting the Flask server
2. Entering a district name
3. Fetching cause lists
4. Viewing downloaded files
5. Using the CLI mode

---

**Disclaimer**: This tool is provided as-is for educational purposes. Users are responsible for complying with all applicable laws and website terms of service when using this application.