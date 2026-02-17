import re
import sys
import os


def validate_cases_tags(file_path):
    if not os.path.exists(file_path):
        print(f"Error: File {file_path} not found.")
        return 1

    with open(file_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    errors = []
    current_section = None

    # Regex for list item: indent, hyphen, code in brackets, content
    # Allows for strict [Code] format.
    # Example: "  - [01] Content"
    pattern = re.compile(r"^(\s*)-\s*\[(.*?)\]\s*(.+)$")

    line_num = 0
    for line in lines:
        line_num += 1
        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith("#"):
            current_section = stripped.lstrip("#").strip()
            # print(f"Checking Section: {current_section}")
            continue

        if stripped.startswith("-"):
            match = pattern.match(line)
            if not match:
                # Check if it's the old format (no brackets)
                # If so, it's an error because we want to enforce the new format.
                errors.append(
                    f"Line {line_num}: Missing code in brackets or invalid format. Content: '{stripped}'"
                )
                continue

            indent = match.group(1)
            code = match.group(2)
            content = match.group(3)

            # Indentation check (optional strictness)
            indent_len = len(indent)
            if indent_len % 2 != 0:
                errors.append(
                    f"Line {line_num}: Indentation should be multiple of 2 spaces. Found {indent_len}."
                )

            # Code check
            if not code:
                errors.append(f"Line {line_num}: Empty code brackets.")

    if errors:
        print("Validation FAILED:")
        for e in errors:
            print(e)
        return 1
    else:
        print("Validation PASSED: All tags are properly formatted with codes.")
        return 0


if __name__ == "__main__":
    target_file = "cases_tags.md"
    if len(sys.argv) > 1:
        target_file = sys.argv[1]

    sys.exit(validate_cases_tags(target_file))
