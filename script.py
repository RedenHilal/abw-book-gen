import json
import re
import jinja2
import os
from google import genai
import time
from functools import wraps
from google.genai import types

API_KEY = os.getenv("BOOK_API") 
client = genai.Client()

int_data = {
            "title": "Antara Monolit dan Mesh: Sebuah Evolusi Digital",
            "nama_penulis": "Yuera Ellen",
            "prakata": "",
            "contents": []
        }

def escape_latex(text):
    """
    Sanitizes AI-generated text to prevent LaTeX compilation errors.
    Escapes special characters: & % $ # _ { } ~ ^ \
    """
    if not isinstance(text, str):
        return text
    
    # Dictionary of escapes
    escapes = {
        '\\': r'\textbackslash{}',
        '{': r'\{',
        '}': r'\}',
        '\\^': r'\^{}',
        '~': r'\~{}',
        '#': r'\#',
        '$': r'\$',
        '%': r'\%',
        '&': r'\&',
        '_': r'\_'
    }
    
    # Apply escapes
    regex = re.compile('|'.join(re.escape(str(key)) for key in escapes.keys()))
    return regex.sub(lambda match: escapes[match.group(0)], text)

def extract_clean_json(raw_text):
    """
    Finds the first opening bracket and last closing bracket
    to safely extract JSON, ignoring any extra garbage data.
    """
    try:
        # Match anything between the first { or [ and the last } or ]
        match = re.search(r'(\{.*\}|\[.*\])', raw_text, re.DOTALL)
        if match:
            return match.group(1)
        return raw_text
    except Exception:
        return raw_text

def retry_api_call(max_retries=5, base_delay=2):
    """
    A decorator that automatically retries a function if it fails.
    Implements exponential backoff to respect API rate limits.
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            retries = 0
            while retries < max_retries:
                try:
                    return func(*args, **kwargs)

                except Exception as e:
                    retries += 1

                    if retries >= max_retries:
                        print(f"\nMax retries ({max_retries}) reached for {func.__name__}. Failing permanently.")
                        raise e

                    sleep_time = base_delay * (2 ** (retries - 1))
                    print(f"\n⚠️ Error in {func.__name__}: {e}")
                    print(f"Retrying in {sleep_time} seconds (Attempt {retries}/{max_retries})...")
                    time.sleep(sleep_time)

        return wrapper
    return decorator

@retry_api_call(max_retries=5, base_delay=2)
def get_chapter_list(main_title):
    system_prompt = """
    You are an expert curriculum designer and book author. 
    Your task is to generate a logical, comprehensive Table of Contents for a textbook.
    
    CRITICAL INSTRUCTION: You must respond ONLY with a raw, valid JSON array. 
    Do not include markdown code blocks (like ```json), greetings, or explanations.
    All content must be in Indonesian.
    """
    
    user_prompt = f"""
    Please generate the table of contents for a book titled: "{main_title}", put at least 15 chapters.
    
    The output MUST exactly match this JSON array schema:
    [
      {{
        "judul_bab": "Name of the Chapter",
        "subbab": [
          {{
            "judul_subbab": "Name of the Subchapter"
          }}
        ]
      }}
    ]
    """
    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json",
            temperature=0.4
        )
    )

    # Parse the text response into a Python list/dictionary
    cleaned = extract_clean_json(response.text)
    print(cleaned)
    
    return json.loads(cleaned)
    


@retry_api_call(max_retries=10, base_delay=4)
def get_chapter_content(main_title, chapter_title, expected_subchapters):
    """
    expected_subchapters should be the list of dicts from get_chapter_list
    e.g., [{"judul_subbab": "Sub 1"}, {"judul_subbab": "Sub 2"}]
    """
    
    subchapters_json_str = json.dumps(expected_subchapters, indent=2)

    system_prompt = """
    You are an expert textbook author and subject matter expert. 
    Your task is to write the complete content for a specific chapter of a book.
    
    LATEX PIPELINE RULES:
    1. The output will be injected directly into a LaTeX compiler. 
    2. STRICT RULE: DO NOT use any Markdown formatting (no **bold**, no *italics*, no # headings) in the "narasi" or "rangkuman" strings. Write in pure, plain text paragraphs.
    3. Use standard Indonesian (Bahasa Indonesia yang baik dan benar).
    
    CONTENT DEPTH RULE:
    You must provide highly detailed, extensive content. Write multiple long paragraphs for every single subchapter. Treat this as a university-level textbook.
    
    CRITICAL INSTRUCTION: You must respond ONLY with a raw, valid JSON object. 
    Do not include markdown code blocks (like ```json).
    """
    
    user_prompt = f"""
    Write the extensive content for the chapter titled "{chapter_title}" for the book "{main_title}".
    
    Please cover the following subchapters exactly as listed:
    {subchapters_json_str}
    
    INSTRUCTIONS:
    - "narasi": Must be comprehensive, very long, and educational (at least 3-4 paragraphs per subchapter).
    - "sumber": You MUST cite at least one real, verifiable book, journal, or academic paper related to this topic. Return this as an array of strings.
    - "uji_pemahaman": Create exactly 10 essay questions.
    - The total content must be at least 7 page worth, including "narasi", "rangkuman", and "uji_pemahaman".
    
    The output MUST exactly match this JSON object schema:
    {{
      "judul_bab": "{chapter_title}",
      "subbab": [
        {{
          "judul_subbab": "Name of Subchapter",
          "narasi": "Detailed educational content in plain text. Paragraph 1... \n\nParagraph 2... \n\nParagraph 3..."
        }}
      ],
      "rangkuman": "A comprehensive summary of the whole chapter in plain text...",
      "sumber": [
        "Nama Penulis, Tahun. Judul Buku/Jurnal. Penerbit.",
        "Nama Penulis, Tahun. Judul Buku/Jurnal. Penerbit."
      ],
      "uji_pemahaman": {{
        "jenis": "essay",
        "soal": [
          "Question 1",
          "Question 2",
          "Question 3",
          "Question 4",
          "Question 5",
          "Question 6",
          "Question 7",
          "Question 8",
          "Question 9",
          "Question 10"
        ]
      }}
    }}
    """
    
    # I notice you switched to gemini-2.5-flash! This is a great choice for faster generation,
    # just keep an eye on the reasoning quality for the essay questions compared to pro.
    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json",
            temperature=0.4
        )
    )

    # Adding a small print statement here helps you monitor the payload size
    cleaned = extract_clean_json(response.text)    
    print(f"Generated payload for '{chapter_title}' ({len(cleaned)} characters)")
    return json.loads(cleaned)

def render_ai_latex(json_data, template_path):
    # 1. Initialize Jinja environment
    # trim_blocks and lstrip_blocks keep the LaTeX code clean and prevent unwanted empty lines
    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader('.'),
        trim_blocks=True,
        lstrip_blocks=True
    )
    
    # 2. Register the LaTeX escaping filter
    env.filters['escape_latex'] = escape_latex
    
    # 3. Load Template
    template = env.get_template(template_path)
    
    # 4. Recursively apply the escape_latex function to the JSON payload
    def sanitize_dict(d):
        if isinstance(d, dict):
            return {k: sanitize_dict(v) for k, v in d.items()}
        elif isinstance(d, list):
            return [sanitize_dict(v) for v in d]
        elif isinstance(d, str):
            return escape_latex(d)
        else:
            return d

    sanitized_data = sanitize_dict(json_data)
    
    # 5. Render
    rendered_tex = template.render(sanitized_data)
    
    return rendered_tex

def iterate_contents(content_list):
    for content in content_list:
        content_result = get_chapter_content(int_data["title"],
                                             content["judul_bab"],
                                             content["subbab"]
                                             )
        print(content_result)
        time.sleep(10);
        int_data["contents"].append(content_result)

# --- Example Usage ---
if __name__ == "__main__":
    int_data["daftar_isi"] = get_chapter_list(int_data["title"])
    iterate_contents(int_data["daftar_isi"])
        
    tex_content = render_ai_latex(int_data, "template.tex")
    
    # Save the ready-to-compile LaTeX file
    with open("output2.tex", "w", encoding="utf-8") as f:
        f.write(tex_content)
        
    print("Successfully generated output2.tex!")
