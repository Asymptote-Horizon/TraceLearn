"""Local image transcription for printed pages."""
from io import BytesIO
from shutil import which
from pathlib import Path
import os
import subprocess

def read_image(data):
    from PIL import Image
    binary=which("tesseract") or os.environ.get("TESSERACT_CMD",r"C:\Program Files\Tesseract-OCR\tesseract.exe")
    if not Path(binary).is_file():
        raise ValueError("Install Tesseract with English data or paste a verified transcript.")
    with Image.open(BytesIO(data)) as im:
        if im.width*im.height>12000000:
            raise ValueError("Image exceeds 12 megapixels.")
        buf=BytesIO()
        im.convert("L").save(buf,"PNG")
    proc=subprocess.run([binary,"stdin","stdout","-l","eng"],input=buf.getvalue(),capture_output=True,timeout=20)
    text=proc.stdout.decode("utf8").strip()
    if proc.returncode or not text:
        raise ValueError("No readable print. Paste a transcript.")
    return text

