# modlist_app

A simple, lightweight Flask web application designed for managing and tracking a collection of game mods. It parses an HTML modlist export and provides an interactive interface to hide, unhide, and keep track of mods across sessions.

## Features

- Parses standard HTML modlist structures using BeautifulSoup
- Web interface to iterate through mods sequentially
- Hide/Unhide toggle functionality
- Session based memory to remember which mods were hidden
- Undo capabilities

## Tech Stack

- Python 3.8+
- Flask (Web framework)
- BeautifulSoup4 (HTML Parsing)
- HTML/CSS (Jinja templates)

## Prerequisites

- Python 3.8 or higher

## Installation

1. Clone this repository:
```bash
git clone https://github.com/Naguroka/modlist_app.git
cd modlist_app
```

2. Install dependencies:
```bash
pip install flask beautifulsoup4
```

## Usage

1. Place your specific `modlist.html` file into the root directory (the script creates a dummy one if it doesn't exist).
2. Start the Flask server:
```bash
python app.py
```

3. Open your web browser and navigate to `http://127.0.0.1:5000`.

## Project Structure

```
modlist_app/
  app.py            # Main Flask server and routing
  templates/        # HTML Jinja templates
  static/           # CSS and JS assets
  modlist.html      # Target modlist file
```
