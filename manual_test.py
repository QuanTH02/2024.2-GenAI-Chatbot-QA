import PyPDF2
import os

# Test PDF reading
pdf_path = "data/data_user/user_1/HealthCareMagic-100k - Copy.pdf"

if os.path.exists(pdf_path):
    print(f"✅ PDF file exists: {pdf_path}")
    
    try:
        with open(pdf_path, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            print(f"📄 Number of pages: {len(pdf_reader.pages)}")
            
            content = ""
            for i, page in enumerate(pdf_reader.pages):
                page_text = page.extract_text()
                content += page_text + "\n"
                print(f"   Page {i+1}: {len(page_text)} characters")
                if i == 0:  # Show preview of first page
                    print(f"   Preview: {page_text[:200]}...")
            
            print(f"\n📊 Total content length: {len(content)} characters")
            print(f"📝 Content preview (first 500 chars):")
            print(content[:500])
            print("...")
            
    except Exception as e:
        print(f"❌ Error reading PDF: {e}")
else:
    print(f"❌ PDF file not found: {pdf_path}") 