from . import *
from ..models import QuestionRequest, UserID, FileDelete
from fastapi import Request
import asyncio


@router.get("/")
def read_root():
    return {
        'Hello This is Rag Langchain application on FastAPI !!!'
    }


@router.post("/get_retriever/")
def get_retriever(user_id: UserID):
    user_vectorstore = VectorStore(user_id.user_id)
    user_db = user_vectorstore.user_db
    user_retriever = user_vectorstore.user_retriever
    retriever_cache[f'{user_id.user_id}'] = user_retriever
    vectorstore_cache[f'{user_id.user_id}'] = user_db
    if user_db is not None:
        return {"OK"}
    else:
        return {"None"}


@router.post('/upload_file/')
async def upload_user_file(file: UploadFile = File(...), user_id: str = Form(...)):
    """Upload file và lưu vào data/data_user cho user cụ thể"""
    try:
        print(f"DEBUG: Uploading file {file.filename} for user {user_id}")
        
        # Kiểm tra file type
        if not file.filename.endswith(('.pdf', '.txt', '.docx')):
            return {"error": "Chỉ hỗ trợ file PDF, TXT, DOCX"}
        
        # Tạo thư mục user nếu chưa có
        import os
        user_folder = f"data/data_user/user_{user_id}"
        os.makedirs(user_folder, exist_ok=True)
        
        # Lưu file vào thư mục user
        file_path = f"{user_folder}/{file.filename}"
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        print(f"DEBUG: File saved to {file_path}")
        
        # Tạo simple text database cho user này
        user_docs = []
        content = ""
        
        # Xử lý các loại file khác nhau
        if file.filename.endswith('.txt'):
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        elif file.filename.endswith('.pdf'):
            try:
                import PyPDF2
                with open(file_path, 'rb') as f:
                    pdf_reader = PyPDF2.PdfReader(f)
                    content = ""
                    for page in pdf_reader.pages:
                        content += page.extract_text() + "\n"
            except Exception as pdf_error:
                print(f"DEBUG: PDF processing error: {pdf_error}")
                content = f"Không thể đọc file PDF: {pdf_error}"
        elif file.filename.endswith('.docx'):
            try:
                from docx import Document
                doc = Document(file_path)
                content = ""
                for paragraph in doc.paragraphs:
                    content += paragraph.text + "\n"
            except Exception as docx_error:
                print(f"DEBUG: DOCX processing error: {docx_error}")
                content = f"Không thể đọc file DOCX: {docx_error}"
        
        # Chia thành chunks nhỏ nếu có content
        if content.strip():
            chunks = [content[i:i+1000] for i in range(0, len(content), 800)]
            for i, chunk in enumerate(chunks):
                if chunk.strip():
                    user_docs.append({
                        'content': chunk.strip(),
                        'source': file.filename,
                        'chunk_id': i
                    })
        
        # Lưu vào cache đơn giản
        if f'user_{user_id}_docs' not in vectorstore_cache:
            vectorstore_cache[f'user_{user_id}_docs'] = []
        vectorstore_cache[f'user_{user_id}_docs'].extend(user_docs)
        
        print(f"DEBUG: Saved {len(user_docs)} chunks to cache for user {user_id}")
        print(f"DEBUG: Total docs in cache for user {user_id}: {len(vectorstore_cache.get(f'user_{user_id}_docs', []))}")
        print(f"DEBUG: Cache keys: {list(vectorstore_cache.keys())}")
        
        return {
            "message": f"Upload thành công file {file.filename}",
            "file_path": file_path,
            "chunks_created": len(user_docs),
            "user_id": user_id,
            "content_preview": content[:200] + "..." if len(content) > 200 else content
        }
        
    except Exception as e:
        print(f"DEBUG: Upload error: {e}")
        return {"error": f"Lỗi upload file: {str(e)}"}


@router.post('/get_answer/')
async def get_response(request: Request):
    # try:
    body = await request.json()
    print(f"DEBUG: Raw request body: {body}")
    
    question_request = QuestionRequest(**body)
    print(f"DEBUG: Parsed question_request: {question_request}")
        
        # Real AI response with Gemini API
        # try:
            # Try to use system retriever first
    system_retriever = None
    try:
        system_retriever = VectorStore(question_request.user_id).system_retriever
        print(f"DEBUG: System retriever loaded successfully for user_id: {question_request.user_id}")
    except Exception as retriever_error:
        print(f"DEBUG: System retriever failed: {retriever_error}")
        system_retriever = None
    
    # Always use direct question handler to avoid FAISS dimension issues
    print(f"DEBUG: Using direct question handler (bypassing retriever)")
    prompt = bot.direct_question_handler(question_request)
    
    generator = bot.send_message(prompt)
    return StreamingResponse(generator, media_type="text/event-stream")
        
        # except Exception as api_error:
        #     print(f"API Error: {api_error}")
        #     # Fallback to mock response if API fails
        #     async def fallback_generator(error_msg):
        #         fallback_response = f"🤖 **Healthcare Demo Response** (API Error)\n\nYour question: '{question_request.question}'\n\nAPI Error occurred: {error_msg}\n\nTo fix this issue:\n1. Ensure you have a valid Google API key in .env file\n2. Check your API quota and limits\n3. Verify your internet connection\n\n⚕️ **Important**: Always consult healthcare professionals for real medical advice."
                
        #         for char in fallback_response:
        #             yield char
        #             await asyncio.sleep(0.01)
            
        #     return StreamingResponse(fallback_generator(str(api_error)), media_type="text/event-stream")
        
    # except Exception as e:
    #     print(f"DEBUG: Error: {e}")
    #     return {"error": str(e)}


@router.post('/get_answer_about_users_data/')
async def get_response_user_data(question_request: QuestionRequest):
    """Hỏi đáp dựa trên file user đã upload"""
    try:
        print(f"DEBUG: Looking for user documents for user_id: {question_request.user_id}")
        
        # Tìm documents của user trong cache
        user_docs_key = f'user_{question_request.user_id}_docs'
        user_docs = vectorstore_cache.get(user_docs_key, [])
        
        if user_docs:
            print(f"DEBUG: Found {len(user_docs)} documents for user {question_request.user_id}")
            
            # Tìm kiếm đơn giản trong documents của user
            question = question_request.question.lower()
            relevant_docs = []
            
            for doc in user_docs:
                if any(word in doc['content'].lower() for word in question.split()):
                    relevant_docs.append(doc)
            
            # Tạo context từ documents tìm được
            if relevant_docs:
                context = "\n\n".join([doc['content'] for doc in relevant_docs[:3]])
                print(f"DEBUG: Found {len(relevant_docs)} relevant documents")
            else:
                context = "\n\n".join([doc['content'] for doc in user_docs[:2]])
                print(f"DEBUG: No specific match, using first 2 documents")
            
            # Thêm thông tin debug vào context
            context = f"[DEBUG: Tìm thấy {len(user_docs)} documents, sử dụng {len(relevant_docs) if relevant_docs else 2} documents]\n\n{context}"
            
            # Tạo prompt với context từ file user
            prompt = bot.create_prompt_with_user_context(question_request, context)
        else:
            print(f"DEBUG: No user documents found, checking if files exist on disk")
            # Kiểm tra xem có file nào trên disk không
            import os
            user_folder = f"data/data_user/user_{question_request.user_id}"
            if os.path.exists(user_folder):
                files = [f for f in os.listdir(user_folder) if os.path.isfile(os.path.join(user_folder, f))]
                if files:
                    # Có file trên disk nhưng không có trong cache - cần xử lý lại
                    print(f"DEBUG: Found {len(files)} files on disk but not in cache, reprocessing...")
                    for filename in files:
                        file_path = os.path.join(user_folder, filename)
                        try:
                            content = ""
                            if filename.endswith('.txt'):
                                with open(file_path, 'r', encoding='utf-8') as f:
                                    content = f.read()
                            elif filename.endswith('.pdf'):
                                import PyPDF2
                                with open(file_path, 'rb') as f:
                                    pdf_reader = PyPDF2.PdfReader(f)
                                    for page in pdf_reader.pages:
                                        content += page.extract_text() + "\n"
                            
                            if content.strip():
                                chunks = [content[i:i+1000] for i in range(0, len(content), 800)]
                                user_docs = []
                                for i, chunk in enumerate(chunks):
                                    if chunk.strip():
                                        user_docs.append({
                                            'content': chunk.strip(),
                                            'source': filename,
                                            'chunk_id': i
                                        })
                                
                                # Lưu vào cache
                                if f'user_{question_request.user_id}_docs' not in vectorstore_cache:
                                    vectorstore_cache[f'user_{question_request.user_id}_docs'] = []
                                vectorstore_cache[f'user_{question_request.user_id}_docs'].extend(user_docs)
                                print(f"DEBUG: Reprocessed {filename}, added {len(user_docs)} chunks to cache")
                        except Exception as e:
                            print(f"DEBUG: Error reprocessing {filename}: {e}")
                    
                    # Thử lại với cache đã được cập nhật
                    user_docs = vectorstore_cache.get(f'user_{question_request.user_id}_docs', [])
                    if user_docs:
                        context = "\n\n".join([doc['content'] for doc in user_docs[:3]])
                        context = f"[REPROCESSED: Tìm thấy và xử lý lại {len(user_docs)} documents từ {len(files)} files]\n\n{context}"
                        prompt = bot.create_prompt_with_user_context(question_request, context)
                    else:
                        fallback_context = f"[ERROR: Có {len(files)} files trên disk nhưng không thể xử lý được. Files: {files}]"
                        prompt = bot.create_prompt_with_user_context(question_request, fallback_context)
                else:
                    fallback_context = "[INFO: Thư mục user tồn tại nhưng không có file nào]"
                    prompt = bot.create_prompt_with_user_context(question_request, fallback_context)
            else:
                fallback_context = "[INFO: User chưa upload file nào. Hãy upload file trước khi hỏi về nội dung file.]"
                prompt = bot.create_prompt_with_user_context(question_request, fallback_context)
        
        # Call Gemini API
        generator = bot.send_message(prompt)
        return StreamingResponse(generator, media_type="text/event-stream")
        
    except Exception as e:
        print(f"DEBUG: Error in user data endpoint: {e}")
        # Fallback to direct question
        prompt = bot.direct_question_handler(question_request)
        generator = bot.send_message(prompt)
        return StreamingResponse(generator, media_type="text/event-stream")
    # except Exception as api_error:
    #     print(f"API Error: {api_error}")
    #     # Fallback to mock response if API fails
    #     async def fallback_generator(error_msg):
    #         fallback_response = f"🤖 **Healthcare Demo Response** (API Error)\n\nYour question: '{question_request.question}'\n\nAPI Error occurred: {error_msg}\n\nTo fix this issue:\n1. Ensure you have a valid Google API key in .env file\n2. Check your API quota and limits\n3. Verify your internet connection\n\n⚕️ **Important**: Always consult healthcare professionals for real medical advice."
            
    #         for char in fallback_response:
    #             yield char
    #             await asyncio.sleep(0.01)
        
    #     return StreamingResponse(fallback_generator(str(api_error)), media_type="text/event-stream")
        
    # except Exception as e:
    #     print(f"DEBUG: Exception in get_answer_about_users_data: {e}")
    #     return {"error": str(e)}


@router.get('/debug_cache/{user_id}')
async def debug_user_cache(user_id: str):
    """Debug endpoint để kiểm tra cache của user"""
    user_docs_key = f'user_{user_id}_docs'
    user_docs = vectorstore_cache.get(user_docs_key, [])
    
    return {
        "user_id": user_id,
        "cache_key": user_docs_key,
        "docs_count": len(user_docs),
        "cache_keys": list(vectorstore_cache.keys()),
        "sample_docs": user_docs[:2] if user_docs else []
    }

@router.get('/get_user_files/{user_id}')
async def get_user_files(user_id: str):
    """Lấy danh sách file user đã upload"""
    try:
        import os
        user_folder = f"data/data_user/user_{user_id}"
        
        if not os.path.exists(user_folder):
            return {"files": [], "message": "User chưa upload file nào"}
        
        files = []
        for filename in os.listdir(user_folder):
            file_path = os.path.join(user_folder, filename)
            if os.path.isfile(file_path):
                file_size = os.path.getsize(file_path)
                files.append({
                    "filename": filename,
                    "size": file_size,
                    "size_mb": round(file_size / (1024*1024), 2)
                })
        
        return {
            "user_id": user_id,
            "files": files,
            "total_files": len(files)
        }
        
    except Exception as e:
        return {"error": f"Lỗi lấy danh sách file: {str(e)}"}


@router.post('/get_answer_simple/')
async def get_response_simple(question_request: QuestionRequest):
    """Non-streaming version for easier testing in Postman"""
    try:
        print(f"DEBUG: Simple endpoint called with question: {question_request.question}")
        
        # Use direct question handler for simplicity
        prompt = bot.direct_question_handler(question_request)
        
        # Get response from Gemini (non-streaming)
        if USE_GEMINI and bot.gemini_client:
            response = bot.gemini_client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt
            )
            return {"response": response.text}
        else:
            return {"error": "Gemini API not configured"}
            
    except Exception as e:
        print(f"DEBUG: Error in simple endpoint: {e}")
        return {"error": str(e)}


@router.delete("/delete_file/")
def delete_file(file: FileDelete):
    user_id = file.user_id
    file_name = file.file_name
    vectorstore = VectorStore(user_id)
    try:
        vectorstore.delete_from_vectorstore(file_name, user_id)
        return 1
    except:
        return 0


@router.get('/test_file_processing/{user_id}')
async def test_file_processing(user_id: str):
    """Test endpoint để kiểm tra xử lý file"""
    try:
        import os
        user_folder = f"data/data_user/user_{user_id}"
        
        if not os.path.exists(user_folder):
            return {"error": "User folder không tồn tại"}
        
        files = [f for f in os.listdir(user_folder) if os.path.isfile(os.path.join(user_folder, f))]
        if not files:
            return {"error": "Không có file nào trong thư mục user"}
        
        results = []
        for filename in files:
            file_path = os.path.join(user_folder, filename)
            try:
                content = ""
                if filename.endswith('.txt'):
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                elif filename.endswith('.pdf'):
                    import PyPDF2
                    with open(file_path, 'rb') as f:
                        pdf_reader = PyPDF2.PdfReader(f)
                        for page in pdf_reader.pages:
                            content += page.extract_text() + "\n"
                elif filename.endswith('.docx'):
                    from docx import Document
                    doc = Document(file_path)
                    for paragraph in doc.paragraphs:
                        content += paragraph.text + "\n"
                
                results.append({
                    "filename": filename,
                    "content_length": len(content),
                    "content_preview": content[:500] + "..." if len(content) > 500 else content,
                    "processing_status": "success" if content.strip() else "empty_content"
                })
                
            except Exception as e:
                results.append({
                    "filename": filename,
                    "error": str(e),
                    "processing_status": "error"
                })
        
        return {
            "user_id": user_id,
            "files_found": len(files),
            "processing_results": results
        }
        
    except Exception as e:
        return {"error": f"Lỗi test file processing: {str(e)}"}
    

