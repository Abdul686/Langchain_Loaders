import pytesseract
from PIL import Image

# 👇 VERY IMPORTANT (bypass PATH completely)
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

text = pytesseract.image_to_string(Image.open("Langchain_loaders/data/images/images.jpg"))
print(text)
