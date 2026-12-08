# Dairy Management System

A Flask web application for managing dairy suppliers, milk collection, product
batches, billing, and sales reports. MySQL stores the application data.

## Requirements

- Python 3.10 or newer
- MySQL Server 8.0 or newer

## Setup on Windows

Run these commands from the repository root in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set `DB_PASSWORD` (and any other connection values) to match
your local MySQL configuration. Do not commit `.env`.

Create the database tables and load the sample data:

```powershell
Get-Content .\project\dairy.sql | mysql -u root -p
```

If MySQL is not on your `PATH`, replace `mysql` with the full path to
`mysql.exe`.

Start the web application:

```powershell
python -m project.app
```

Open <http://127.0.0.1:5000> in your browser. The app uses Flask's development
server; do not use it as a production server.

## Libraries and assets

- **Flask**: web server, routing, and HTML templates.
- **MySQL Connector/Python**: connection to MySQL.
- **python-dotenv**: reads local database settings from `.env`.
- **Plus Jakarta Sans**: font loaded from Google Fonts.
- **html2pdf.js 0.9.3**: billing-page PDF export, loaded from cdnjs.

The HTML/CSS/JavaScript interface otherwise uses the browser's built-in APIs;
there is no frontend package manager or build step.

## Project layout

```text
project/
  app.py           Flask routes and API
  db_connect.py    MySQL connection configuration
  dairy.sql        Database schema and sample data
templates/         Jinja HTML pages
static/
  css/style.css    Application styles
  js/main.js       Shared browser utilities
.env.example       Local database configuration template
requirements.txt   Python dependencies
```
