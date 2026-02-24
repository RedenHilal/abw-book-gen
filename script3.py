import json
from docxtpl import DocxTemplate

def generate_document(json_filepath, template_filepath, output_filepath):
    try:
        with open(json_filepath, 'r', encoding='utf-8') as file:
            context = json.load(file)
            context['chr'] = chr

        doc = DocxTemplate(template_filepath)

        doc.render(context)

        doc.save(output_filepath)
        print(f"Success! Document saved to: {output_filepath}")

    except FileNotFoundError as e:
        print(f"Error: Could not find file. {e}")
    except json.JSONDecodeError:
        print("Error: The JSON file is invalid or poorly formatted.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    JSON_FILE = "content.json"
    TEMPLATE_FILE = "input/template.docx"   
    OUTPUT_FILE = "output/docxtpl1.docx"  

    generate_document(JSON_FILE, TEMPLATE_FILE, OUTPUT_FILE)
