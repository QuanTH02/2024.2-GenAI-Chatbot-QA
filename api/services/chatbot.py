from . import *
from ..models import QuestionRequest
from langchain_google_genai import ChatGoogleGenerativeAI
import google.generativeai as genai
from google import genai as google_genai


class ChatBot:
    def __init__(self):
        self.model_llm = None
        self.gemini_client = None
        
        # Initialize model based on configuration
        if USE_GEMINI and GOOGLE_API_KEY:
            # Configure direct Gemini API client
            self.gemini_client = google_genai.Client(api_key=GOOGLE_API_KEY)
            print(f"✅ Initialized direct Gemini client with model: {GEMINI_MODEL}")
        else:
            # Default to OpenAI
            self.model_reformulate_question = ChatOpenAI(temperature=TEMPERATURE, model=MODEL_LLM)
            
        self.model_rerank = Ranker(model_name=MODEL_RERANK, max_length=5000)
        self.sender = ['human', 'ai']

    # Reformulate the question based on history
    def reformulate_question(self, question, history):
        # Convert history from list of tuples to string
        if not history:
            return question
            
        try:
            # Format history properly - history is list of tuples [(sender, message), ...]
            if isinstance(history, list):
                history_text = ""
                for sender, message in history:
                    history_text += f"{sender}: {message}\n"
            else:
                history_text = str(history)
                
            if not history_text.strip():
                return question
            
            prompt_text = f"""Based on this chat history, rewrite the user's question to be more specific and clear:

Chat history:
{history_text}

User's question: {question}

Rewritten question:"""
            
            if USE_GEMINI and self.gemini_client:
                # Use direct Gemini API
                response = self.gemini_client.models.generate_content(
                    model=GEMINI_MODEL,
                    contents=prompt_text.strip()
                )
                return response.text
            else:
                # Use OpenAI via LangChain
                result = self.model_reformulate_question.invoke(prompt_text.strip())
                if hasattr(result, 'content'):
                    return result.content
                else:
                    return str(result)
        except Exception as e:
            print(f"DEBUG: Reformulate question failed: {e}")
            # Fallback to original question if reformulation fails
            return question

    # Retrieve relevant data
    def retriever(self, question, retriever):
        compressor = FlashrankRerank(client=self.model_rerank, top_n=5)  # Khai báo model rerank
        # retrieve data trước, sau đó bỏ vào model rerank để tính lại kết quả
        compression_retriever = ContextualCompressionRetriever(base_compressor=compressor, base_retriever=retriever)

        compressed_docs = compression_retriever.invoke(question)

        content_text = "\n\n---\n\n".join([doc.page_content for doc in compressed_docs
                                           if doc.metadata['relevance_score'] > 0.5])
        return compressed_docs, content_text

    # Get response
    def prompt_llm(self, question, context, history):
        # Format history properly
        if isinstance(history, list):
            history_text = ""
            for sender, message in history:
                history_text += f"{sender}: {message}\n"
        else:
            history_text = str(history)
            
        # Create a simple string prompt for better Gemini compatibility
        prompt_text = f"""
{PROMPT_TEMPLATE}

Chat history:
{history_text}

Context about relevant data:
{context}

Answer the question based on the above context: {question}
"""
        return prompt_text.strip()

    def question_handler(self, retriever, question_request: QuestionRequest):
        question = question_request.question
        conversation_id = question_request.conversation_id

        # Get history and generate new question
        history = sql_conn.get_chat_history(conversation_id)
        new_question = self.reformulate_question(question, history)

        # Retrieve and get answer
        context = self.retriever(new_question, retriever=retriever)[1]
        prompt = self.prompt_llm(new_question, context, history)
        return prompt

    def direct_question_handler(self, question_request: QuestionRequest):
        """Handle questions directly without retriever - for when no user data is available"""
        question = question_request.question
        conversation_id = question_request.conversation_id

        # Get history and format it properly
        history = sql_conn.get_chat_history(conversation_id)
        
        # Format history properly
        if isinstance(history, list):
            history_text = ""
            for sender, message in history:
                history_text += f"{sender}: {message}\n"
        else:
            history_text = str(history)
        
        # Simplified prompt for better Gemini compatibility
        prompt_text = f"""You are a professional Healthcare Consultant AI. Provide accurate, evidence-based health information while prioritizing patient safety.

Chat history:
{history_text}

Please answer this healthcare question: {question}

Important: This information is for educational purposes only. Always consult healthcare professionals for personalized medical advice."""
        
        return prompt_text.strip()

    def create_prompt_with_user_context(self, question_request: QuestionRequest, context: str):
        """Tạo prompt với context từ file user đã upload"""
        question = question_request.question
        conversation_id = question_request.conversation_id

        # Get history and format it properly
        history = sql_conn.get_chat_history(conversation_id)
        
        # Format history properly
        if isinstance(history, list):
            history_text = ""
            for sender, message in history:
                history_text += f"{sender}: {message}\n"
        else:
            history_text = str(history)
        
        # Tạo prompt với context từ file user - với hướng dẫn rõ ràng hơn
        prompt_text = f"""You are a professional AI assistant with access to documents that the user has uploaded. You MUST answer based on the uploaded file content provided below.

IMPORTANT INSTRUCTIONS:
- You DO have access to the user's uploaded files through the content provided below
- You MUST use the file content to answer questions about the uploaded documents
- DO NOT say you have "no memory" or "cannot access files" - you have the file content right here
- If asked about uploaded files, refer to and summarize the content provided below
- Answer in Vietnamese if the user asks in Vietnamese

Chat history:
{history_text}

=== UPLOADED FILE CONTENT ===
{context}
=== END OF FILE CONTENT ===

User's question: {question}

Based on the uploaded file content above, please provide a comprehensive answer. If the user asks about summarizing the file, provide a detailed summary of the content shown above.

Remember: You DO have access to the uploaded file content - it's provided in the context above."""
        
        return prompt_text.strip()

    async def send_message(self, prompt) -> AsyncIterable[str]:
        # Convert prompt to string if it's not already
        if not isinstance(prompt, str):
            if hasattr(prompt, 'text'):
                prompt_text = prompt.text
            elif hasattr(prompt, 'content'):
                prompt_text = prompt.content
            else:
                prompt_text = str(prompt)
        else:
            prompt_text = prompt
            
        try:
            if USE_GEMINI and self.gemini_client:
                # Use direct Gemini API (non-streaming for now)
                print(f"DEBUG: Calling Gemini API with model: {GEMINI_MODEL}")
                response = self.gemini_client.models.generate_content(
                    model=GEMINI_MODEL,
                    contents=prompt_text
                )
                
                # Simulate streaming by yielding character by character
                response_text = response.text
                for char in response_text:
                    yield char
                    await asyncio.sleep(0.01)  # Small delay for streaming effect
                    
            else:
                # Use OpenAI with LangChain streaming
                callback = AsyncIteratorCallbackHandler()
                self.model_llm = ChatOpenAI(
                    temperature=TEMPERATURE,
                    model=MODEL_LLM,
                    streaming=True,
                    callbacks=[callback]
                )
                
                task = asyncio.create_task(
                    self.model_llm.ainvoke(prompt_text)
                )

                async for token in callback.aiter():
                    if token:  # Only yield non-empty tokens
                        yield token
                        
                # Wait for task completion
                await task
                callback.done.set()
            
        except Exception as e:
            print(f"❌ API error: {e}")
            # Yield error message as fallback
            error_msg = f"🤖 **Healthcare AI Response**\n\nI apologize, but I'm experiencing technical difficulties. Here's some general guidance:\n\nFor your question: '{prompt_text[:100]}...'\n\n⚕️ **Important**: Please consult with qualified healthcare professionals for personalized medical advice, diagnosis, or treatment recommendations.\n\n🔧 **Technical Note**: {str(e)}"
            for char in error_msg:
                yield char
                await asyncio.sleep(0.01)



        
    
