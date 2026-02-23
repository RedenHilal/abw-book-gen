import json
import os
from jinja2 import Environment, FileSystemLoader


def generate_latex(json_file, template_file, output_file):
    
    print(f"Loading data from {json_file}...")
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    print(f"Loading template {template_file}...")
    env = Environment(loader=FileSystemLoader('.'))
    
    template = env.get_template(template_file)

    print("Rendering LaTeX document...")
    rendered_latex = template.render(data)

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(rendered_latex)
        
    print(f"Success! Document saved to {output_file}")

if __name__ == "__main__":
    
    generate_latex('content.json', 'template.tex', 'output.tex')
