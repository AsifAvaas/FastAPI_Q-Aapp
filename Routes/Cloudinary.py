import os
import asyncio
import tempfile
import pdfplumber
from docx import Document
from pptx import Presentation
from fastapi import UploadFile, File, HTTPException, APIRouter
from dotenv import load_dotenv
import cloudinary
from cloudinary.uploader import upload
from PIL import Image
import pytesseract
from pdf2image import convert_from_path

load_dotenv()

router = APIRouter(prefix="/cloud", tags=["Questions"])

cloudinary.config(
    cloud_name=os.getenv("Cloudinary_cloud"),
    api_key=os.getenv("Cloudinary_API_Key"),
    api_secret=os.getenv("Cloudinary_API_Secret"),
)

ALLOWED_TYPES = [
    "application/pdf",  # PDF
    "application/msword",  # DOC
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",  # DOCX
    "application/vnd.ms-powerpoint",  # PPT
    "application/vnd.openxmlformats-officedocument.presentationml.presentation",  # PPTX
]



def extract_text(file_path, file_type):
    text = ""
    
    if file_type == "application/pdf":
        # Extract text with pdfplumber
        import pdfplumber
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
        # OCR fallback if no text found
        if not text.strip():
            images = convert_from_path(file_path)
            for img in images:
                text += pytesseract.image_to_string(img)
    
    elif file_type in ["application/msword",
                       "application/vnd.openxmlformats-officedocument.wordprocessingml.document"]:
        from docx import Document
        doc = Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"
        # Optional: extract images for OCR
        for rel in doc.part._rels:
            rel = doc.part._rels[rel]
            if "image" in rel.target_ref:
                img_data = rel.target_part.blob
                img = Image.open(io.BytesIO(img_data))
                text += "\n" + pytesseract.image_to_string(img)
    
    elif file_type in ["application/vnd.ms-powerpoint",
                       "application/vnd.openxmlformats-officedocument.presentationml.presentation"]:
        from pptx import Presentation
        prs = Presentation(file_path)
        for slide in prs.slides:
            for shape in slide.shapes:
                if shape.has_text_frame:
                    for para in shape.text_frame.paragraphs:
                        text += para.text + "\n"
                # Extract images for OCR
                if hasattr(shape, "image"):
                    img = shape.image
                    pil_img = Image.open(io.BytesIO(img.blob))
                    text += "\n" + pytesseract.image_to_string(pil_img)
    
    return text.strip()

@router.post('/upload')
async def upload_to_cloud(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Invalid file type")
    
    # Save temp file
    suffix = os.path.splitext(file.filename)[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    # Extract text automatically
    extracted_text = extract_text(tmp_path, file.content_type)

    # Upload to Cloudinary
    file_name, file_ext = os.path.splitext(file.filename)
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(
        None,
        lambda: upload(
            tmp_path,
            folder="FastApi_Test",
            resource_type="raw",
            public_id=file_name,
            overwrite=True,
            format=file_ext.lstrip(".")
        )
    )

    os.remove(tmp_path)

    return {"url": result["secure_url"], "text": extracted_text or None}




# def extract_pdf_text(file_path):
#     text = ""
#     with pdfplumber.open(file_path) as pdf:
#         for page in pdf.pages:
#             text += page.extract_text() or ""
#     return text.strip()

# def extract_docx_text(file_path):
#     text = ""
#     doc = Document(file_path)
#     for para in doc.paragraphs:
#         text += para.text + "\n"
#     return text.strip()

# def extract_pptx_text(file_path):
#     text = ""
#     prs = Presentation(file_path)
#     for slide in prs.slides:
#         for shape in slide.shapes:
#             if shape.has_text_frame:
#                 for paragraph in shape.text_frame.paragraphs:
#                     text += paragraph.text + "\n"
#     return text.strip()





# @router.post('/upload')
# async def upload_to_cloud(file: UploadFile = File(...)):
#     # Validate file type
#     if file.content_type not in ALLOWED_TYPES:
#         raise HTTPException(
#             status_code=400,
#             detail="Invalid file type. Only PDF, DOC/DOCX, and PPT/PPTX files are allowed."
#         )

#     # Save file temporarily for processing
#     with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp:
#         tmp.write(await file.read())
#         tmp_path = tmp.name

#     extracted_text = ""
#     if file.content_type == "application/pdf":
#         extracted_text = extract_pdf_text(tmp_path)
#     elif file.content_type in [
#         "application/msword",
#         "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
#     ]:
#         extracted_text = extract_docx_text(tmp_path)
#     elif file.content_type == "application/vnd.openxmlformats-officedocument.presentationml.presentation":
#         extracted_text = extract_pptx_text(tmp_path)

#     # Reset file pointer for Cloudinary upload
#     file.file.seek(0)

#     # Extract name without extension
#     file_name, file_ext = os.path.splitext(file.filename)

#     # Upload to Cloudinary
#     loop = asyncio.get_event_loop()
#     result = await loop.run_in_executor(
#         None,
#         lambda: upload(
#             tmp_path,  # use temp file path for upload
#             folder="FastApi_Test",
#             resource_type="raw",
#             public_id=file_name,
#             overwrite=True,
#             format=file_ext.lstrip(".")
#         )
#     )

#     # Cleanup temp file
#     os.remove(tmp_path)

#     return {
#         "url": result["secure_url"],
#         "text": extracted_text if extracted_text else None
#     }
