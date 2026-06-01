# Academic Portal Data Extractor

A Python-based automation tool using Selenium to safely parse web directories, bypass basic dynamic anti-spam email obfuscation (`onclick` events), and extract registration status details into Excel spreadsheets.

## Features

* **Anti-Spam De-obfuscation:** Automatically detects and triggers dynamically generated `mailto` fields masked by Javascript `onclick` safety routines, with a fallback Regex parser.
* **Flexible Excel Integration:** Reads an input list of user IDs or placeholder emails, automatically detects the correct target column, and outputs a structured results file.
* **Isolated Browser Sessions:** Creates a temporary, self-contained Chrome user profile directory inside the project folder to prevent overlapping with your personal browser sessions.
* **Manual Authentication Buffer:** Provides a 60-second window during startup for manual login and Multi-Factor Authentication (MFA/2FA) before automation takes over.

## Prerequisites

Before running the script, make sure you have Python installed, along with the required dependencies.

1. Clone or download this repository to your local machine.
2. Install the required Python packages by running:
```bash
   pip install -r requirements.txt

# Line 98: Change to your actual platform login page
   URL_LOGIN = "[https://exemplo.plataforma.edu/login](https://exemplo.plataforma.edu/login)" 
   
   # Line 114: Adjust the query parameters URL pattern
   url_consulta = f"[https://exemplo.plataforma.edu/consulta?id=](https://exemplo.plataforma.edu/consulta?id=){codigo}"

python main.py
