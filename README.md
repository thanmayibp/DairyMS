# Dairy Management System

A web application for managing dairy suppliers, milk collection, product
batches, billing, and sales reports.

## Technologies

| Technology | Purpose |
| --- | --- |
| Python 3.10+ | Application language |
| Flask | Web server, routing, and API endpoints |
| Jinja | Server-rendered HTML templates (included with Flask) |
| MySQL 8.0+ | Relational database |
| MySQL Connector/Python | Python-to-MySQL connectivity |
| python-dotenv | Loads local database configuration from `.env` |
| HTML, CSS, JavaScript | Browser interface; no frontend build step |
| html2pdf.js 0.9.3 | PDF export on the billing page (loaded from cdnjs) |
| Plus Jakarta Sans | UI font (loaded from Google Fonts) |

Python dependencies are listed in [`requirements.txt`](requirements.txt).

## Requirements

- Python 3.10 or newer
- MySQL Server 8.0 or newer
- Windows PowerShell (commands below use PowerShell syntax)

## Installation and setup

### 1. Create a virtual environment and install dependencies

Run these commands from the repository root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell prevents environment activation, run pip and the app using the
virtual environment's interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Configure MySQL credentials

Create your local configuration file and edit it:

```powershell
Copy-Item .env.example .env
notepad .env
```

In the root `.env` file, change the `DB_PASSWORD` value to your local MySQL
password. Also update `DB_HOST`, `DB_PORT`, `DB_USER`, or `DB_NAME` if your
MySQL settings differ. For example:

```env
DB_PASSWORD=your_local_mysql_password
```

Replace the example value with your actual password. `.env` is ignored by Git;
do not commit database credentials. Each person running the project should
create their own `.env`.

### 3. Create and seed the database

From the repository root, run:

```powershell
Get-Content .\project\dairy.sql | mysql -u root -p
```

Enter the MySQL password when prompted. This SQL file creates the
`dairy_system` database, tables, and sample data. If `mysql` is not on your
`PATH`, replace it with the full path to your MySQL `mysql.exe`.

### 4. Run the application

```powershell
python -m project.app
```

Open <http://127.0.0.1:5000> in your browser. If the virtual environment is not
activated, run `.\.venv\Scripts\python.exe -m project.app` instead.

Flask's built-in server is for local development only; use a production WSGI
server for deployment.

## Project structure

```text
project/
  __init__.py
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
## Future Enhancements

Improved inventory tracking

Advanced sales reports

Additional dairy management features