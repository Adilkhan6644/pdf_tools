from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import FileResponse
from typing import List, Optional
import zipfile
import os
from app.services.pdf_tools import PDFToolsService
from app.utils.file_handler import save_multiple_files, get_output_path, cleanup_temp_files
from pydantic import BaseModel

router = APIRouter()


class SplitRequest(BaseModel):
    page_ranges: List[tuple]  # List of (start, end) tuples


@router.post("/merge")
async def merge_pdfs(files: List[UploadFile] = File(...)):
    """
    Merge multiple PDF files into one
    """
    if len(files) < 2:
        raise HTTPException(status_code=400, detail="At least 2 PDF files required for merging")
    
    try:
        # Save uploaded files
        pdf_paths = await save_multiple_files(files, "merge")
        
        # Merge PDFs
        output_path = PDFToolsService.merge_pdfs(pdf_paths, "merged.pdf")
        
        # Cleanup uploaded files
        cleanup_temp_files(pdf_paths)
        
        return FileResponse(
            output_path,
            media_type="application/pdf",
            filename="merged.pdf",
            headers={"Content-Disposition": "attachment; filename=merged.pdf"}
        )
    except Exception as e:
        cleanup_temp_files(pdf_paths if 'pdf_paths' in locals() else [])
        raise HTTPException(status_code=500, detail=f"Error merging PDFs: {str(e)}")


@router.post("/split")
async def split_pdf(
    file: UploadFile = File(...),
    page_ranges: str = Form(...)  # JSON string: "[[0,2],[3,5]]"
):
    """
    Split PDF by page ranges
    Format: page_ranges should be JSON array of [start, end] arrays (0-indexed)
    Example: "[[0,2],[3,5]]" splits into pages 1-3 and 4-6
    """
    import json
    
    try:
        # Parse page ranges
        ranges = json.loads(page_ranges)
        if not isinstance(ranges, list) or not all(isinstance(r, list) and len(r) == 2 for r in ranges):
            raise ValueError("Invalid page_ranges format")
        
        # Save uploaded file
        from app.utils.file_handler import save_uploaded_file
        pdf_path = await save_uploaded_file(file, "split")
        
        # Split PDF
        output_paths = PDFToolsService.split_pdf(pdf_path, ranges, "split")
        
        # Create ZIP if multiple files
        if len(output_paths) > 1:
            zip_path = get_output_path("split_pdfs.zip")
            with zipfile.ZipFile(zip_path, 'w') as zipf:
                for i, path in enumerate(output_paths):
                    zipf.write(path, f"part_{i+1}.pdf")
            
            # Cleanup individual files
            cleanup_temp_files(output_paths)
            cleanup_temp_files([pdf_path])
            
            return FileResponse(
                zip_path,
                media_type="application/zip",
                filename="split_pdfs.zip"
            )
        else:
            cleanup_temp_files([pdf_path])
            return FileResponse(
                output_paths[0],
                media_type="application/pdf",
                filename="split.pdf"
            )
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON format for page_ranges")
    except Exception as e:
        cleanup_temp_files([pdf_path] if 'pdf_path' in locals() else [])
        raise HTTPException(status_code=500, detail=f"Error splitting PDF: {str(e)}")


@router.post("/extract-pages")
async def extract_pages(
    file: UploadFile = File(...),
    page_numbers: str = Form(...)  # JSON array: "[1,3,5]"
):
    """
    Extract specific pages from PDF
    page_numbers: JSON array of page numbers (1-indexed)
    Example: "[1,3,5]" extracts pages 1, 3, and 5
    """
    import json
    
    try:
        # Parse page numbers
        pages = json.loads(page_numbers)
        if not isinstance(pages, list) or not all(isinstance(p, int) for p in pages):
            raise ValueError("Invalid page_numbers format")
        
        # Save uploaded file
        from app.utils.file_handler import save_uploaded_file
        pdf_path = await save_uploaded_file(file, "extract")
        
        # Extract pages
        output_path = PDFToolsService.extract_pages(pdf_path, pages, "extracted.pdf")
        
        # Cleanup
        cleanup_temp_files([pdf_path])
        
        return FileResponse(
            output_path,
            media_type="application/pdf",
            filename="extracted.pdf"
        )
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON format for page_numbers")
    except Exception as e:
        cleanup_temp_files([pdf_path] if 'pdf_path' in locals() else [])
        raise HTTPException(status_code=500, detail=f"Error extracting pages: {str(e)}")


@router.post("/compress")
async def compress_pdf(
    file: UploadFile = File(...),
    compression_level: str = Form("medium")  # "low", "medium", "high"
):
    """
    Compress PDF file
    compression_level: "low", "medium", or "high"
    """
    if compression_level not in ["low", "medium", "high"]:
        raise HTTPException(status_code=400, detail="compression_level must be 'low', 'medium', or 'high'")
    
    try:
        # Save uploaded file
        from app.utils.file_handler import save_uploaded_file
        pdf_path = await save_uploaded_file(file, "compress")
        
        # Compress PDF
        result = PDFToolsService.compress_pdf(pdf_path, compression_level, "compressed.pdf")
        
        # Cleanup
        cleanup_temp_files([pdf_path])
        
        return {
            "message": "PDF compressed successfully",
            "compression_info": {
                "original_size": result["original_size_formatted"],
                "compressed_size": result["compressed_size_formatted"],
                "reduction_percentage": result["reduction_percentage"]
            },
            "download_url": f"/api/pdf/download/{os.path.basename(result['output_path'])}"
        }
    except Exception as e:
        cleanup_temp_files([pdf_path] if 'pdf_path' in locals() else [])
        raise HTTPException(status_code=500, detail=f"Error compressing PDF: {str(e)}")


@router.get("/info")
async def get_pdf_info(file: UploadFile = File(...)):
    """
    Get PDF information (page count, file size, metadata)
    """
    try:
        from app.utils.file_handler import save_uploaded_file
        pdf_path = await save_uploaded_file(file, "info")
        
        info = PDFToolsService.get_pdf_info(pdf_path)
        
        # Cleanup
        cleanup_temp_files([pdf_path])
        
        return info
    except Exception as e:
        cleanup_temp_files([pdf_path] if 'pdf_path' in locals() else [])
        raise HTTPException(status_code=500, detail=f"Error getting PDF info: {str(e)}")


@router.get("/download/{filename}")
async def download_file(filename: str):
    """Download processed file"""
    from app.utils.file_handler import OUTPUT_DIR
    file_path = OUTPUT_DIR / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        str(file_path),
        media_type="application/octet-stream",
        filename=filename
    )

