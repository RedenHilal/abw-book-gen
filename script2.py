import json
import os
from jinja2 import Environment, FileSystemLoader


def generate_latex(json_file, template_file, output_file):
    """Reads JSON and Jinja template, then generates the final LaTeX file."""
    
    # Load JSON data
    print(f"Loading data from {json_file}...")
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Setup Jinja2 Environment
    # We load templates from the current directory
    print(f"Loading template {template_file}...")
    env = Environment(loader=FileSystemLoader('.'))
    
    # Load the specific template
    template = env.get_template(template_file)

    # Render the template with the JSON data
    print("Rendering LaTeX document...")
    rendered_latex = template.render(data)

    # Save the output
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(rendered_latex)
        
    print(f"Success! Document saved to {output_file}")

if __name__ == "__main__":
    
    generate_latex('content.json', 'template.tex', 'output.tex')
