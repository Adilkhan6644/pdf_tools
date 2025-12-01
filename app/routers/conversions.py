from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import FileResponse
from typing import List, Optional
import zipfile
import os
from app.services.converter_service import ConverterService
from app.utils.file_handler import save_uploaded_file, save_multiple_files, get_output_path, cleanup_temp_files

router = APIRouter()


# ========== CONVERT TO PDF ==========

@router.post("/word-to-pdf")
async def word_to_pdf(file: UploadFile = File(...)):
    """Convert Word document (DOCX) to PDF"""
    if not file.filename.endswith(('.docx', '.doc')):
        raise HTTPException(status_code=400, detail="File must be a Word document (.docx or .doc)")
    
    try:
        word_path = await save_uploaded_file(file, "word_to_pdf")
        output_path = ConverterService.word_to_pdf(word_path, "converted.pdf")
        
        cleanup_temp_files([word_path])
        
        return FileResponse(
            output_path,
            media_type="application/pdf",
            filename="converted.pdf"
        )
    except Exception as e:
        cleanup_temp_files([word_path] if 'word_path' in locals() else [])
        raise HTTPException(status_code=500, detail=f"Error converting Word to PDF: {str(e)}")


@router.post("/excel-to-pdf")
async def excel_to_pdf(file: UploadFile = File(...)):
    """Convert Excel workbook (XLSX) to PDF"""
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="File must be an Excel file (.xlsx or .xls)")
    
    try:
        excel_path = await save_uploaded_file(file, "excel_to_pdf")
        output_path = ConverterService.excel_to_pdf(excel_path, "converted.pdf")
        
        cleanup_temp_files([excel_path])
        
        return FileResponse(
            output_path,
            media_type="application/pdf",
            filename="converted.pdf"
        )
    except Exception as e:
        cleanup_temp_files([excel_path] if 'excel_path' in locals() else [])
        raise HTTPException(status_code=500, detail=f"Error converting Excel to PDF: {str(e)}")


@router.post("/powerpoint-to-pdf")
async def powerpoint_to_pdf(file: UploadFile = File(...)):
    """Convert PowerPoint presentation (PPTX) to PDF"""
    if not file.filename.endswith(('.pptx', '.ppt')):
        raise HTTPException(status_code=400, detail="File must be a PowerPoint file (.pptx or .ppt)")
    
    try:
        pptx_path = await save_uploaded_file(file, "powerpoint_to_pdf")
        output_path = ConverterService.powerpoint_to_pdf(pptx_path, "converted.pdf")
        
        cleanup_temp_files([pptx_path])
        
        return FileResponse(
            output_path,
            media_type="application/pdf",
            filename="converted.pdf"
        )
    except Exception as e:
        cleanup_temp_files([pptx_path] if 'pptx_path' in locals() else [])
        raise HTTPException(status_code=500, detail=f"Error converting PowerPoint to PDF: {str(e)}")


@router.post("/image-to-pdf")
async def image_to_pdf(file: UploadFile = File(...)):
    """Convert single image to PDF"""
    if not file.filename.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff')):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    try:
        image_path = await save_uploaded_file(file, "image_to_pdf")
        output_path = ConverterService.image_to_pdf(image_path, "converted.pdf")
        
        cleanup_temp_files([image_path])
        
        return FileResponse(
            output_path,
            media_type="application/pdf",
            filename="converted.pdf"
        )
    except Exception as e:
        cleanup_temp_files([image_path] if 'image_path' in locals() else [])
        raise HTTPException(status_code=500, detail=f"Error converting image to PDF: {str(e)}")


@router.post("/images-to-pdf")
async def images_to_pdf(files: List[UploadFile] = File(...)):
    """Convert multiple images to a single PDF"""
    if len(files) == 0:
        raise HTTPException(status_code=400, detail="At least one image file required")
    
    try:
        image_paths = await save_multiple_files(files, "images_to_pdf")
        output_path = ConverterService.images_to_pdf(image_paths, "converted.pdf")
        
        cleanup_temp_files(image_paths)
        
        return FileResponse(
            output_path,
            media_type="application/pdf",
            filename="converted.pdf"
        )
    except Exception as e:
        cleanup_temp_files(image_paths if 'image_paths' in locals() else [])
        raise HTTPException(status_code=500, detail=f"Error converting images to PDF: {str(e)}")


@router.post("/html-to-pdf")
async def html_to_pdf(
    html_content: str = Form(None),
    file: UploadFile = File(None)
):
    """Convert HTML to PDF (provide either html_content or html file)"""
    if not html_content and not file:
        raise HTTPException(status_code=400, detail="Either html_content or html file must be provided")
    
    try:
        if file:
            if not file.filename.endswith(('.html', '.htm')):
                raise HTTPException(status_code=400, detail="File must be an HTML file")
            html_path = await save_uploaded_file(file, "html_to_pdf")
            output_path = ConverterService.html_file_to_pdf(html_path, "converted.pdf")
            cleanup_temp_files([html_path])
        else:
            output_path = ConverterService.html_to_pdf(html_content, "converted.pdf")
        
        return FileResponse(
            output_path,
            media_type="application/pdf",
            filename="converted.pdf"
        )
    except Exception as e:
        cleanup_temp_files([html_path] if 'html_path' in locals() else [])
        raise HTTPException(status_code=500, detail=f"Error converting HTML to PDF: {str(e)}")


# ========== CONVERT FROM PDF ==========

@router.post("/pdf-to-word")
async def pdf_to_word(file: UploadFile = File(...)):
    """Convert PDF to Word document (DOCX)"""
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="File must be a PDF")
    
    try:
        pdf_path = await save_uploaded_file(file, "pdf_to_word")
        output_path = ConverterService.pdf_to_word(pdf_path, "converted.docx")
        
        cleanup_temp_files([pdf_path])
        
        return FileResponse(
            output_path,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            filename="converted.docx"
        )
    except Exception as e:
        cleanup_temp_files([pdf_path] if 'pdf_path' in locals() else [])
        raise HTTPException(status_code=500, detail=f"Error converting PDF to Word: {str(e)}")


@router.post("/pdf-to-excel")
async def pdf_to_excel(file: UploadFile = File(...)):
    """Convert PDF tables to Excel (XLSX)"""
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="File must be a PDF")
    
    try:
        pdf_path = await save_uploaded_file(file, "pdf_to_excel")
        output_path = ConverterService.pdf_to_excel(pdf_path, "converted.xlsx")
        
        cleanup_temp_files([pdf_path])
        
        return FileResponse(
            output_path,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename="converted.xlsx"
        )
    except Exception as e:
        cleanup_temp_files([pdf_path] if 'pdf_path' in locals() else [])
        raise HTTPException(status_code=500, detail=f"Error converting PDF to Excel: {str(e)}")


@router.post("/pdf-to-powerpoint")
async def pdf_to_powerpoint(file: UploadFile = File(...)):
    """Convert PDF pages to PowerPoint slides (PPTX)"""
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="File must be a PDF")
    
    try:
        pdf_path = await save_uploaded_file(file, "pdf_to_powerpoint")
        output_path = ConverterService.pdf_to_powerpoint(pdf_path, "converted.pptx")
        
        cleanup_temp_files([pdf_path])
        
        return FileResponse(
            output_path,
            media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
            filename="converted.pptx"
        )
    except Exception as e:
        cleanup_temp_files([pdf_path] if 'pdf_path' in locals() else [])
        raise HTTPException(status_code=500, detail=f"Error converting PDF to PowerPoint: {str(e)}")


@router.post("/pdf-to-images")
async def pdf_to_images(
    file: UploadFile = File(...),
    format: str = Form("png"),  # "png" or "jpg"
    dpi: int = Form(200)
):
    """Convert PDF pages to images"""
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="File must be a PDF")
    
    if format not in ["png", "jpg", "jpeg"]:
        raise HTTPException(status_code=400, detail="Format must be 'png' or 'jpg'")
    
    try:
        pdf_path = await save_uploaded_file(file, "pdf_to_images")
        output_paths = ConverterService.pdf_to_images(pdf_path, format, dpi)
        
        # Create ZIP file
        zip_path = get_output_path("pdf_images.zip")
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            for path in output_paths:
                zipf.write(path, os.path.basename(path))
        
        # Cleanup
        cleanup_temp_files([pdf_path] + output_paths)
        
        return FileResponse(
            zip_path,
            media_type="application/zip",
            filename="pdf_images.zip"
        )
    except Exception as e:
        cleanup_temp_files([pdf_path] if 'pdf_path' in locals() else [])
        raise HTTPException(status_code=500, detail=f"Error converting PDF to images: {str(e)}")


@router.post("/pdf-to-text")
async def pdf_to_text(file: UploadFile = File(...)):
    """Extract text from PDF to TXT file"""
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="File must be a PDF")
    
    try:
        pdf_path = await save_uploaded_file(file, "pdf_to_text")
        output_path = ConverterService.pdf_to_text(pdf_path, "extracted_text.txt")
        
        cleanup_temp_files([pdf_path])
        
        return FileResponse(
            output_path,
            media_type="text/plain",
            filename="extracted_text.txt"
        )
    except Exception as e:
        cleanup_temp_files([pdf_path] if 'pdf_path' in locals() else [])
        raise HTTPException(status_code=500, detail=f"Error extracting text from PDF: {str(e)}")

