import re
def clean_text(text):
    cleaned_text=text.strip()
    cleaned_text=re.sub(r"\n{3,}", "\n\n", cleaned_text)
    cleaned_text = re.sub(r"[ \t]+", " ", cleaned_text)
    return cleaned_text