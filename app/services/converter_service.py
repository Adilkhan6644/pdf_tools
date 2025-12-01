from pathlib import Path
from typing import Optional
import fitz  # PyMuPDF
from PIL import Image
import pdf2image
from docx import Document
from docx.shared import Inches
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from pptx import Presentation
from pptx.util import Inches as PptInches
from app.utils.file_handler import get_output_path
import io

# Try to import weasyprint, make it optional (requires system libraries on Windows)
try:
    import weasyprint
    WEASYPRINT_AVAILABLE = True
except (ImportError, OSError):
    WEASYPRINT_AVAILABLE = False
    weasyprint = None

# Try to import pdfkit as alternative (requires wkhtmltopdf binary)
try:
    import pdfkit
    PDFKIT_AVAILABLE = True
except ImportError:
    PDFKIT_AVAILABLE = False
    pdfkit = None


class ConverterService:
    """Service for document conversions"""
    
    # ========== CONVERT TO PDF ==========
    
    @staticmethod
    def word_to_pdf(word_path: str, output_filename: str = "converted.pdf") -> str:
        """Convert Word document to PDF"""
        # Note: This is a basic implementation
        # For better results, use LibreOffice command line: libreoffice --headless --convert-to pdf
        # Or use python-docx to read and reportlab to write
        
        output_path = get_output_path(output_filename)
        
        # Using PyMuPDF to create PDF from Word content
        # This is a simplified version - for production, use LibreOffice or cloud service
        doc = Document(word_path)
        pdf_doc = fitz.open()
        
        for para in doc.paragraphs:
            page = pdf_doc.new_page(width=612, height=792)  # US Letter size
            page.insert_text((50, 50), para.text, fontsize=12)
        
        pdf_doc.save(output_path)
        pdf_doc.close()
        
        return output_path
    
    @staticmethod
    def excel_to_pdf(excel_path: str, output_filename: str = "converted.pdf") -> str:
        """Convert Excel workbook to PDF"""
        output_path = get_output_path(output_filename)
        
        # Open Excel file
        wb = openpyxl.load_workbook(excel_path)
        pdf_doc = fitz.open()
        
        # Convert each sheet to PDF pages
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            
            # Create a new page for each sheet
            page = pdf_doc.new_page(width=842, height=595)  # A4 landscape
            
            y_position = 50
            page.insert_text((50, y_position), f"Sheet: {sheet_name}", fontsize=14)
            y_position += 30
            
            # Add cell data (simplified - for production, use better formatting)
            for row in ws.iter_rows(values_only=True):
                x_position = 50
                row_text = " | ".join(str(cell) if cell is not None else "" for cell in row)
                if row_text.strip():
                    page.insert_text((x_position, y_position), row_text[:100], fontsize=10)
                    y_position += 20
                    if y_position > 550:  # New page if needed
                        page = pdf_doc.new_page(width=842, height=595)
                        y_position = 50
        
        wb.close()
        pdf_doc.save(output_path)
        pdf_doc.close()
        
        return output_path
    
    @staticmethod
    def powerpoint_to_pdf(pptx_path: str, output_filename: str = "converted.pdf") -> str:
        """Convert PowerPoint presentation to PDF"""
        output_path = get_output_path(output_filename)
        
        prs = Presentation(pptx_path)
        pdf_doc = fitz.open()
        
        # Convert each slide to PDF page
        for slide_num, slide in enumerate(prs.slides):
            page = pdf_doc.new_page(width=792, height=612)  # 10x7.5 inches
            
            # Extract text from slide
            slide_text = []
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text:
                    slide_text.append(shape.text)
            
            # Add text to PDF page
            y_position = 50
            for text in slide_text:
                # Split long text into lines
                lines = text.split('\n')
                for line in lines[:20]:  # Limit lines per page
                    if line.strip():
                        page.insert_text((50, y_position), line[:100], fontsize=12)
                        y_position += 20
                        if y_position > 550:
                            break
        
        pdf_doc.save(output_path)
        pdf_doc.close()
        
        return output_path
    
    @staticmethod
    def image_to_pdf(image_path: str, output_filename: str = "converted.pdf") -> str:
        """Convert image to PDF"""
        output_path = get_output_path(output_filename)
        
        img = Image.open(image_path)
        # Convert to RGB if necessary
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        img.save(output_path, 'PDF', resolution=100.0)
        return output_path
    
    @staticmethod
    def images_to_pdf(image_paths: list, output_filename: str = "converted.pdf") -> str:
        """Convert multiple images to a single PDF"""
        output_path = get_output_path(output_filename)
        
        images = []
        for img_path in image_paths:
            img = Image.open(img_path)
            if img.mode != 'RGB':
                img = img.convert('RGB')
            images.append(img)
        
        if images:
            images[0].save(
                output_path,
                'PDF',
                resolution=100.0,
                save_all=True,
                append_images=images[1:]
            )
        
        return output_path
    
    @staticmethod
    def html_to_pdf(html_content: str, output_filename: str = "converted.pdf") -> str:
        """Convert HTML content to PDF using pdfkit (alternative to WeasyPrint)"""
        output_path = get_output_path(output_filename)
        
        # Try pdfkit first (simpler on Windows)
        if PDFKIT_AVAILABLE:
            try:
                # pdfkit configuration - use custom path for wkhtmltopdf
                import os
                wkhtmltopdf_path = r"C:\Program Files (x86)\wkhtmltopdf\bin\wkhtmltopdf.exe"
                
                if os.path.exists(wkhtmltopdf_path):
                    config = pdfkit.configuration(wkhtmltopdf=wkhtmltopdf_path)
                else:
                    # Try default configuration if custom path doesn't exist
                    config = pdfkit.configuration()
                
                pdfkit.from_string(html_content, output_path, configuration=config)
                return output_path
            except Exception as e:
                # If pdfkit fails, fall back to weasyprint if available
                if WEASYPRINT_AVAILABLE:
                    weasyprint.HTML(string=html_content).write_pdf(output_path)
                    return output_path
                else:
                    raise ImportError(
                        f"PDFKit failed: {str(e)}. "
                        "Please ensure wkhtmltopdf is installed at C:\\Program Files (x86)\\wkhtmltopdf\\bin\\wkhtmltopdf.exe"
                    )
        elif WEASYPRINT_AVAILABLE:
            # Fall back to weasyprint if pdfkit not available
            weasyprint.HTML(string=html_content).write_pdf(output_path)
            return output_path
        else:
            raise ImportError(
                "Neither PDFKit nor WeasyPrint is available. "
                "For HTML to PDF conversion, please install one of:\n"
                "1. pdfkit + wkhtmltopdf: pip install pdfkit, then download wkhtmltopdf from https://wkhtmltopdf.org/downloads.html\n"
                "2. weasyprint (requires GTK libraries on Windows)"
            )
    
    @staticmethod
    def html_file_to_pdf(html_path: str, output_filename: str = "converted.pdf") -> str:
        """Convert HTML file to PDF using pdfkit (alternative to WeasyPrint)"""
        output_path = get_output_path(output_filename)
        
        # Try pdfkit first (simpler on Windows)
        if PDFKIT_AVAILABLE:
            try:
                # pdfkit configuration - use custom path for wkhtmltopdf
                import os
                wkhtmltopdf_path = r"C:\Program Files (x86)\wkhtmltopdf\bin\wkhtmltopdf.exe"
                
                if os.path.exists(wkhtmltopdf_path):
                    config = pdfkit.configuration(wkhtmltopdf=wkhtmltopdf_path)
                else:
                    # Try default configuration if custom path doesn't exist
                    config = pdfkit.configuration()
                
                pdfkit.from_file(html_path, output_path, configuration=config)
                return output_path
            except Exception as e:
                # If pdfkit fails, fall back to weasyprint if available
                if WEASYPRINT_AVAILABLE:
                    weasyprint.HTML(filename=html_path).write_pdf(output_path)
                    return output_path
                else:
                    raise ImportError(
                        f"PDFKit failed: {str(e)}. "
                        "Please ensure wkhtmltopdf is installed at C:\\Program Files (x86)\\wkhtmltopdf\\bin\\wkhtmltopdf.exe"
                    )
        elif WEASYPRINT_AVAILABLE:
            # Fall back to weasyprint if pdfkit not available
            weasyprint.HTML(filename=html_path).write_pdf(output_path)
            return output_path
        else:
            raise ImportError(
                "Neither PDFKit nor WeasyPrint is available. "
                "For HTML to PDF conversion, please install one of:\n"
                "1. pdfkit + wkhtmltopdf: pip install pdfkit, then download wkhtmltopdf from https://wkhtmltopdf.org/downloads.html\n"
                "2. weasyprint (requires GTK libraries on Windows)"
            )
    
    # ========== CONVERT FROM PDF ==========
    
    @staticmethod
    def pdf_to_images(pdf_path: str, output_format: str = "png", dpi: int = 200) -> list:
        """Convert PDF pages to images"""
        images = pdf2image.convert_from_path(pdf_path, dpi=dpi)
        output_paths = []
        
        for i, image in enumerate(images):
            output_filename = f"page_{i+1}.{output_format}"
            output_path = get_output_path(output_filename)
            image.save(output_path, output_format.upper())
            output_paths.append(output_path)
        
        return output_paths
    
    @staticmethod
    def pdf_to_text(pdf_path: str, output_filename: str = "extracted_text.txt") -> str:
        """Extract text from PDF"""
        output_path = get_output_path(output_filename)
        
        pdf = fitz.open(pdf_path)
        text_content = []
        
        for page_num in range(len(pdf)):
            page = pdf[page_num]
            text = page.get_text()
            text_content.append(f"--- Page {page_num + 1} ---\n{text}\n")
        
        pdf.close()
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(text_content))
        
        return output_path
    
    @staticmethod
    def pdf_to_word(pdf_path: str, output_filename: str = "converted.docx") -> str:
        """Convert PDF to Word document"""
        output_path = get_output_path(output_filename)
        
        pdf = fitz.open(pdf_path)
        doc = Document()
        
        for page_num in range(len(pdf)):
            page = pdf[page_num]
            text = page.get_text()
            
            # Add page break for subsequent pages
            if page_num > 0:
                doc.add_page_break()
            
            # Add text to document
            for para_text in text.split('\n'):
                if para_text.strip():
                    doc.add_paragraph(para_text)
        
        pdf.close()
        doc.save(output_path)
        
        return output_path
    
    @staticmethod
    def pdf_to_excel(pdf_path: str, output_filename: str = "converted.xlsx") -> str:
        """Convert PDF tables to Excel"""
        import pdfplumber
        
        output_path = get_output_path(output_filename)
        
        wb = Workbook()
        wb.remove(wb.active)  # Remove default sheet
        
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                tables = page.extract_tables()
                
                if tables:
                    for table_num, table in enumerate(tables):
                        ws = wb.create_sheet(title=f"Page{page_num+1}_Table{table_num+1}")
                        
                        for row in table:
                            ws.append(row)
        
        # If no tables found, create a sheet with extracted text
        if len(wb.worksheets) == 0:
            ws = wb.create_sheet(title="Extracted_Text")
            pdf = fitz.open(pdf_path)
            for page_num in range(len(pdf)):
                text = pdf[page_num].get_text()
                ws.append([f"Page {page_num + 1}"])
                for line in text.split('\n'):
                    if line.strip():
                        ws.append([line])
            pdf.close()
        
        wb.save(output_path)
        return output_path
    
    @staticmethod
    def pdf_to_powerpoint(pdf_path: str, output_filename: str = "converted.pptx") -> str:
        """Convert PDF pages to PowerPoint slides"""
        output_path = get_output_path(output_filename)
        
        pdf = fitz.open(pdf_path)
        prs = Presentation()
        prs.slide_width = PptInches(10)
        prs.slide_height = PptInches(7.5)
        
        for page_num in range(len(pdf)):
            page = pdf[page_num]
            
            # Create slide
            slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout
            
            # Extract text
            text = page.get_text()
            
            # Add text box
            left = top = PptInches(0.5)
            width = PptInches(9)
            height = PptInches(6.5)
            txBox = slide.shapes.add_textbox(left, top, width, height)
            tf = txBox.text_frame
            tf.text = text[:1000]  # Limit text length
            
            # Optionally add page number
            page_num_shape = slide.shapes.add_textbox(
                PptInches(9), PptInches(7), PptInches(1), PptInches(0.5)
            )
            page_num_shape.text = f"Page {page_num + 1}"
        
        pdf.close()
        prs.save(output_path)
        
        return output_path

