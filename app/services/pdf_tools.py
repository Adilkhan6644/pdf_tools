import fitz  # PyMuPDF
from pathlib import Path
from typing import List, Optional
import pikepdf
from app.utils.file_handler import get_output_path, get_file_size, format_file_size


class PDFToolsService:
    """Service for PDF manipulation operations"""
    
    @staticmethod
    def merge_pdfs(pdf_paths: List[str], output_filename: str = "merged.pdf") -> str:
        """Merge multiple PDFs into one"""
        output_path = get_output_path(output_filename)
        
        merged_pdf = fitz.open()
        
        for pdf_path in pdf_paths:
            pdf = fitz.open(pdf_path)
            merged_pdf.insert_pdf(pdf)
            pdf.close()
        
        merged_pdf.save(output_path)
        merged_pdf.close()
        
        return output_path
    
    @staticmethod
    def split_pdf(pdf_path: str, page_ranges: List[tuple], output_filename: str = "split") -> List[str]:
        """
        Split PDF by page ranges
        page_ranges: List of tuples (start_page, end_page) - 0-indexed
        """
        pdf = fitz.open(pdf_path)
        output_paths = []
        
        for i, (start, end) in enumerate(page_ranges):
            new_pdf = fitz.open()
            new_pdf.insert_pdf(pdf, from_page=start, to_page=end)
            
            output_path = get_output_path(f"{output_filename}_part_{i+1}.pdf")
            new_pdf.save(output_path)
            new_pdf.close()
            output_paths.append(output_path)
        
        pdf.close()
        return output_paths
    
    @staticmethod
    def extract_pages(pdf_path: str, page_numbers: List[int], output_filename: str = "extracted.pdf") -> str:
        """Extract specific pages from PDF (1-indexed page numbers)"""
        pdf = fitz.open(pdf_path)
        new_pdf = fitz.open()
        
        # Convert to 0-indexed
        page_indices = [p - 1 for p in page_numbers if 1 <= p <= len(pdf)]
        
        for page_idx in page_indices:
            new_pdf.insert_pdf(pdf, from_page=page_idx, to_page=page_idx)
        
        output_path = get_output_path(output_filename)
        new_pdf.save(output_path)
        new_pdf.close()
        pdf.close()
        
        return output_path
    
    @staticmethod
    def compress_pdf(pdf_path: str, compression_level: str = "medium", output_filename: str = "compressed.pdf") -> dict:
        """
        Compress PDF file
        compression_level: 'low', 'medium', 'high'
        Returns: dict with output_path, original_size, compressed_size, reduction_percentage
        """
        output_path = get_output_path(output_filename)
        
        # Open with pikepdf for compression
        pdf = pikepdf.Pdf.open(pdf_path)
        
        # Compression settings based on level
        if compression_level == "high":
            # Aggressive compression
            pdf.save(
                output_path,
                compress_streams=True,
                preserve_pdfa=True,
                object_stream_mode=pikepdf.ObjectStreamMode.generate
            )
        elif compression_level == "medium":
            # Balanced compression
            pdf.save(
                output_path,
                compress_streams=True,
                preserve_pdfa=True
            )
        else:  # low
            # Minimal compression
            pdf.save(
                output_path,
                compress_streams=True
            )
        
        pdf.close()
        
        # Calculate file sizes
        original_size = get_file_size(pdf_path)
        compressed_size = get_file_size(output_path)
        reduction = ((original_size - compressed_size) / original_size) * 100 if original_size > 0 else 0
        
        return {
            "output_path": output_path,
            "original_size": original_size,
            "compressed_size": compressed_size,
            "original_size_formatted": format_file_size(original_size),
            "compressed_size_formatted": format_file_size(compressed_size),
            "reduction_percentage": round(reduction, 2)
        }
    
    @staticmethod
    def get_pdf_info(pdf_path: str) -> dict:
        """Get PDF information"""
        pdf = fitz.open(pdf_path)
        info = {
            "page_count": len(pdf),
            "file_size": get_file_size(pdf_path),
            "file_size_formatted": format_file_size(get_file_size(pdf_path)),
            "metadata": pdf.metadata
        }
        pdf.close()
        return info

