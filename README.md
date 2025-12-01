# PDF Utility API

FastAPI-based backend for PDF tools and document conversions.

## Features

### PDF Tools
- **Merge PDFs**: Combine multiple PDF files into one
- **Split PDF**: Split PDF by page ranges
- **Extract Pages**: Extract specific pages from PDF
- **Compress PDF**: Compress PDF with low/medium/high compression levels
- **PDF Info**: Get PDF information (page count, size, metadata)

### Conversions TO PDF
- Word (DOCX) → PDF
- Images (JPG, PNG, etc.) → PDF
- Multiple Images → Single PDF
- HTML → PDF

### Conversions FROM PDF
- PDF → Word (DOCX)
- PDF → Excel (XLSX)
- PDF → PowerPoint (PPTX)
- PDF → Images (PNG/JPG)
- PDF → Text (TXT)

## Setup

### Prerequisites
- Python 3.8+
- pip

### Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. For PDF to Image conversion, install poppler:
   - **Windows**: Download from [poppler-windows](https://github.com/oschwartz10612/poppler-windows/releases) and add to PATH
   - **Linux**: `sudo apt-get install poppler-utils`
   - **Mac**: `brew install poppler`

3. For HTML to PDF conversion, install wkhtmltopdf:
   - **Windows**: Download installer from [wkhtmltopdf downloads](https://wkhtmltopdf.org/downloads.html)
   - **Linux**: `sudo apt-get install wkhtmltopdf`
   - **Mac**: `brew install wkhtmltopdf`
   - After installation, ensure `wkhtmltopdf` is in your system PATH

3. Run the server:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### PDF Tools (`/api/pdf`)
- `POST /api/pdf/merge` - Merge multiple PDFs
- `POST /api/pdf/split` - Split PDF by page ranges
- `POST /api/pdf/extract-pages` - Extract specific pages
- `POST /api/pdf/compress` - Compress PDF
- `GET /api/pdf/info` - Get PDF information

### Conversions (`/api/convert`)
- `POST /api/convert/word-to-pdf` - Convert Word to PDF
- `POST /api/convert/image-to-pdf` - Convert image to PDF
- `POST /api/convert/images-to-pdf` - Convert multiple images to PDF
- `POST /api/convert/html-to-pdf` - Convert HTML to PDF
- `POST /api/convert/pdf-to-word` - Convert PDF to Word
- `POST /api/convert/pdf-to-excel` - Convert PDF to Excel
- `POST /api/convert/pdf-to-powerpoint` - Convert PDF to PowerPoint
- `POST /api/convert/pdf-to-images` - Convert PDF to images
- `POST /api/convert/pdf-to-text` - Extract text from PDF

## Project Structure

```
pdf converter/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── pdf_tools.py     # PDF manipulation endpoints
│   │   └── conversions.py   # Conversion endpoints
│   ├── services/
│   │   ├── __init__.py
│   │   ├── pdf_tools.py     # PDF manipulation logic
│   │   └── converter_service.py  # Conversion logic
│   └── utils/
│       ├── __init__.py
│       └── file_handler.py  # File handling utilities
├── uploads/                 # Temporary upload storage
├── outputs/                  # Processed files
├── temp/                     # Temporary files
├── requirements.txt
└── README.md
```

## Usage Examples

### Merge PDFs
```bash
curl -X POST "http://localhost:8000/api/pdf/merge" \
  -F "files=@file1.pdf" \
  -F "files=@file2.pdf"
```

### Compress PDF
```bash
curl -X POST "http://localhost:8000/api/pdf/compress" \
  -F "file=@document.pdf" \
  -F "compression_level=high"
```

### Convert Word to PDF
```bash
curl -X POST "http://localhost:8000/api/convert/word-to-pdf" \
  -F "file=@document.docx"
```

## Notes

- Files are temporarily stored in `uploads/` and `outputs/` directories
- Temporary files are cleaned up after processing
- For production, consider implementing:
  - File size limits
  - Rate limiting
  - Authentication
  - Cloud storage (S3)
  - Background job processing (Celery)

