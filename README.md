# String Analyzer API

This is a REST API I built for the HNG Backend Track Stage 1 assessment. It analyzes strings and stores information about them like length, character count, whether it's a palindrome, etc.

## Live Demo

🚀 **The API is live at:** https://web-production-8fba7.up.railway.app

You can test it right now without installing anything! Just replace `http://127.0.0.1:8000` with the live URL in any of the examples below.

For example:
```bash
curl https://web-production-8fba7.up.railway.app/strings
```

## What Does It Do?

You can send any string to the API and it will:
- Calculate the length
- Check if it's a palindrome (reads same forwards and backwards)
- Count unique characters
- Count how many words are in it
- Create a SHA-256 hash
- Show how many times each character appears

## What You Need

- Python 3.8 or higher
- pip (comes with Python)
- A code editor (I use VS Code)

## Installation Steps

### 1. Get the code

```bash
cd c:\Users\Excelsior_13\ProjectFiles\hng\backend_track\stage_1\string_analyzer_project
```

### 2. Set up a virtual environment

This keeps your project dependencies separate from other Python projects.

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**On Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` appear in your terminal when it's activated.

### 3. Install required packages

```bash
pip install -r requirements.txt
```

This installs Django, Django REST Framework, and other dependencies.

## Configuration

Create a file called `.env` in the main project folder with these settings:

```
SECRET_KEY="django-insecure-jsvrk^h8&bmzxv=2*c0mf#6d(4c=(u#%keggjwl5jo)a$e!a#g"
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
```

**Note:** The SECRET_KEY here is just for development. Don't use this in production!

## Running the Project

1. Make sure your virtual environment is activated (you should see `(venv)` in your terminal)

2. Run migrations (sets up the database):
```bash
python manage.py migrate
```

3. Start the server:
```bash
python manage.py runserver
```

4. Open your browser and go to `http://127.0.0.1:8000/strings`

You should see an empty list `{"data": [], "count": 0, "filters_applied": {}}`

**Note:** The live production version is running at https://web-production-8fba7.up.railway.app if you want to test without running it locally!

## How to Use the API

### Creating a String Analysis

Send a POST request to `/strings` with a JSON body:

```bash
curl -X POST http://127.0.0.1:8000/strings \
  -H "Content-Type: application/json" \
  -d "{\"value\": \"hello world\"}"
```

You'll get back something like:
```json
{
  "id": "b94d27b9934d3e08a52e52d7da7dabfac484efe37a5380ee9088f7ace2efcde9",
  "value": "hello world",
  "properties": {
    "length": 11,
    "is_palindrome": false,
    "unique_characters": 8,
    "word_count": 2,
    "sha256_hash": "b94d27b9934d3e08a52e52d7da7dabfac484efe37a5380ee9088f7ace2efcde9",
    "character_frequency_map": {
      "h": 1,
      "e": 1,
      "l": 3,
      "o": 2,
      " ": 1,
      "w": 1,
      "r": 1,
      "d": 1
    }
  },
  "created_at": "2025-08-27T10:00:00Z"
}
```

### Getting a Specific String

```bash
curl http://127.0.0.1:8000/strings/hello%20world
```

(Note: `%20` is the URL-encoded space character)

### Listing All Strings

```bash
curl http://127.0.0.1:8000/strings
```

### Filtering Strings

You can filter by different properties:

```bash
# Get only palindromes
curl "http://127.0.0.1:8000/strings?is_palindrome=true"

# Get strings with at least 5 characters
curl "http://127.0.0.1:8000/strings?min_length=5"

# Get strings with exactly 2 words
curl "http://127.0.0.1:8000/strings?word_count=2"

# Combine filters
curl "http://127.0.0.1:8000/strings?is_palindrome=true&word_count=1"
```

### Natural Language Queries (Cool Feature!)

You can also use plain English to filter:

```bash
curl "http://127.0.0.1:8000/strings/filter-by-natural-language?query=all%20single%20word%20palindromic%20strings"
```

Try these queries:
- "all single word palindromic strings"
- "strings longer than 10 characters"
- "strings containing the letter z"

### Deleting a String

```bash
curl -X DELETE http://127.0.0.1:8000/strings/hello%20world
```

## Testing with Python

If you prefer Python over curl:

```python
import requests

# Create a string
response = requests.post(
    'http://127.0.0.1:8000/strings',
    json={'value': 'racecar'}
)
print(response.json())

# Get all palindromes
response = requests.get(
    'http://127.0.0.1:8000/strings',
    params={'is_palindrome': 'true'}
)
print(response.json())
```

## Project Structure

```
string_analyzer_project/
├── api/                    # Main app folder
│   ├── analyzer.py         # Does the string analysis
│   ├── nlp_parser.py       # Handles natural language queries
│   ├── store.py            # In-memory storage
│   ├── urls.py             # API routes
│   └── views.py            # API logic
├── string_analyzer/        # Project settings
│   ├── settings.py         # Django configuration
│   └── urls.py             # Main URL config
├── .env                    # Environment variables (don't commit this!)
├── manage.py               # Django management script
├── README.md               # This file
└── requirements.txt        # Python packages needed
```

## Packages Used

- **Django** - The web framework
- **Django REST Framework** - Makes building APIs easier
- **python-decouple** - For managing environment variables
- **gunicorn** - For production deployment

## Important Notes

⚠️ **Data is stored in memory** - When you restart the server, all data is lost. This is fine for testing but you'd want a real database for production.

⚠️ **The SECRET_KEY in .env is for development only** - Generate a new one for production!

## Common Errors and Fixes

**"No module named 'rest_framework'"**
- Make sure you activated your virtual environment and ran `pip install -r requirements.txt`

**"String already exists in the system"**
- This means you already analyzed that exact string. This is actually working as intended!

## What I Learned

Building this project taught me:
- How to structure a Django REST API
- Working with serializers for data validation
- Implementing custom filtering logic
- Parsing natural language queries (this was tricky!)
- Proper error handling with different HTTP status codes


Built for HNG Internship Backend Track Stage 1
