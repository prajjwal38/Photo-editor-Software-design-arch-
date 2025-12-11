import fitz  # PyMuPDF
import cv2
import numpy as np
from PIL import Image
import io

INPUT_PDF = r"C:\Users\PC\Downloads\Handson_assignment_03.pdf"
OUTPUT_PDF = "output.pdf"

# DESIRED_COLOR = (255, 0, 0)  # Blue ink in BGR format

# def recolor_image(pil_image):
#     img = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
#     gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

#     # Detect dark ink
#     _, mask = cv2.threshold(gray, 175, 255, cv2.THRESH_BINARY_INV)

#     color_layer = np.zeros_like(img)
#     color_layer[:] = DESIRED_COLOR

#     recolored = cv2.bitwise_and(color_layer, color_layer, mask=mask)
#     final = cv2.addWeighted(img, 0.3, recolored, 0.7, 0)

#     return Image.fromarray(cv2.cvtColor(final, cv2.COLOR_BGR2RGB))

# def process_pdf(input_pdf, output_pdf):
#     doc = fitz.open(input_pdf)
#     new_doc = fitz.open()

#     print(f"Processing {len(doc)} pages...")

#     for i, page in enumerate(doc):
#         print(f"Recoloring page {i + 1}/{len(doc)}")

#         # Convert page to image
#         pix = page.get_pixmap(dpi=200)
#         pil_img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

#         # Recolor page
#         recolored = recolor_image(pil_img)

#         # Convert recolored image to bytes buffer
#         img_buffer = io.BytesIO()
#         recolored.save(img_buffer, format="PNG")
#         img_bytes = img_buffer.getvalue()

#         # Create a page in new PDF with the same size
#         rect = page.rect
#         img_page = new_doc.new_page(width=rect.width, height=rect.height)

#         # Insert image to fill page
#         img_page.insert_image(rect, stream=img_bytes)

#     new_doc.save(output_pdf)
#     new_doc.close()
#     doc.close()

#     print(f"\n✨ Done! Saved → {output_pdf}")

# if __name__ == "__main__":
#     process_pdf(INPUT_PDF, OUTPUT_PDF)

# import fitz   # PyMuPDF
# from PIL import Image
# import io

# INPUT_PDF = "input.pdf"
# OUTPUT_PDF = "scanned_output.pdf"
DPI = 200  # Increase for higher quality scan

def scan_pdf(input_pdf, output_pdf, dpi=200):
    doc = fitz.open(input_pdf)
    new_doc = fitz.open()

    print(f"Scanning {len(doc)} pages...")

    for i, page in enumerate(doc):
        print(f"Creating scanned version of page {i + 1}/{len(doc)}")

        # Convert page to an image
        pix = page.get_pixmap(dpi=dpi)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

        # Convert image to bytes (PNG-like quality)
        img_bytes = io.BytesIO()
        img.save(img_bytes, format="PNG")
        img_bytes = img_bytes.getvalue()

        # Make a new page with same size
        rect = page.rect
        new_page = new_doc.new_page(width=rect.width, height=rect.height)

        # Insert the image as full background
        new_page.insert_image(rect, stream=img_bytes)

    new_doc.save(output_pdf)
    new_doc.close()
    doc.close()

    print(f"\n📄 Scan completed → {output_pdf}")

if __name__ == "__main__":
    scan_pdf(INPUT_PDF, OUTPUT_PDF, DPI)
