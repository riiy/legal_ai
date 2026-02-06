import json
import re
import os

def clean_html(raw_html):
    """
    Remove HTML tags from a string.
    """
    if not raw_html:
        return ""
    cleanr = re.compile('<.*?>')
    cleantext = re.sub(cleanr, '', raw_html)
    return cleantext

def main():
    input_filename = 'legal_cases.json'
    output_filename = 'legal_cases_cleaned.txt'
    
    # Check if input file exists
    if not os.path.exists(input_filename):
        print(f"Error: {input_filename} not found.")
        return

    print(f"Processing {input_filename}...")
    
    count = 0
    with open(input_filename, 'r', encoding='utf-8') as infile, \
         open(output_filename, 'w', encoding='utf-8') as outfile:
        
        for line in infile:
            line = line.strip()
            if not line:
                continue
            
            try:
                data = json.loads(line)
                qw_content = data.get('qwContent')
                
                if qw_content:
                    cleaned_text = clean_html(qw_content)
                    outfile.write(cleaned_text + "\n" + "-" * 4 + "\n")
                    count += 1
            except json.JSONDecodeError as e:
                print(f"Error decoding JSON on line: {e}")
                continue

    print(f"Finished. Extracted and cleaned {count} records.")
    print(f"Results saved to {output_filename}")

if __name__ == "__main__":
    main()
