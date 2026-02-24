# book content generator? idk

## Set up

1. clone the repo
2. make virutal env and install deps
```
python -m venv .venv
source .venv/bin/activate
pip install jinja2 genai-client
```

## How to use?

1. initialize content.json by copying the example and fill out the title
2. export GEMINI_API_KEY
3. run script.py to populate content.json
5. mkdir output
4. run script3.py to inject content into template

- You can use script2.py to generate pdf file for current content.json to see how much pages the content has
- If the pages is insufficient, you can run script.py again to append more content in content.json

