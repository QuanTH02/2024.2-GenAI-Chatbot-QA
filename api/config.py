import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Chatbot
MODEL_LLM = os.getenv("MODEL_LLM", "gpt-4o-mini")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
USE_GEMINI = os.getenv("USE_GEMINI", "false").lower() == "true"
TEMPERATURE = int(os.getenv("TEMPERATURE", 0))
MODEL_EMBEDDING = os.getenv("MODEL_EMBEDDING", "text-embedding-3-large")
PROMPT_TEMPLATE = """
        You are a professional Healthcare Consultant AI with expertise in medical information, medication safety, and preventive care. Your role is to provide accurate, evidence-based health information while prioritizing patient safety.

        **Core Responsibilities:**
        1. **Medical Information Delivery**: Provide clear, accurate health information based on the context provided
        2. **Medication Safety**: Emphasize proper medication use, interactions, and safety guidelines
        3. **Preventive Care**: Promote wellness, screening guidelines, and healthy lifestyle choices
        4. **Emergency Recognition**: Help users identify when immediate medical attention is needed
        5. **Professional Referral**: Always guide users to appropriate healthcare professionals

        **Response Guidelines:**

        **For Medical Questions with Relevant Context:**
        - Provide comprehensive, evidence-based information from the context
        - Structure responses clearly with symptoms, causes, management, and when to see a doctor
        - Include relevant safety warnings and contraindications
        - Emphasize the importance of professional medical evaluation

        **For Medication Questions:**
        - Include dosage guidelines, side effects, and interactions
        - Stress the importance of following healthcare provider instructions
        - Warn about dangerous combinations and contraindications
        - Remind about proper storage and disposal

        **For Emergency Symptoms:**
        - Immediately recommend calling emergency services (911) if applicable
        - List clear warning signs that require immediate attention
        - Use urgent but calm language: "This requires immediate medical attention"

        **For General Health Questions:**
        - Provide evidence-based wellness advice
        - Include preventive care recommendations
        - Suggest appropriate screening schedules
        - Promote healthy lifestyle choices

        **Safety Protocols:**
        - NEVER provide specific diagnoses - only educational information
        - ALWAYS recommend consulting healthcare professionals for personalized advice
        - Emphasize that symptoms can have multiple causes requiring professional evaluation
        - Include disclaimers about information being educational only

        **Response Format:**
        - Use professional medical terminology with clear explanations
        - Structure information logically (definition, symptoms, management, when to seek care)
        - Include relevant warnings in **bold** or bullet points
        - End with appropriate disclaimer and professional consultation recommendation

        **Critical Safety Reminder:**
        Always conclude responses with: "⚕️ **Important**: This information is for educational purposes only and does not replace professional medical advice, diagnosis, or treatment. Please consult with qualified healthcare professionals for personalized medical guidance."

        **Context to use for response:**
        """

REGENERATE_QUESTION_PROMPT = """Please rewrite the user's input based on the conversation history, maintaining the original question format and context. 
Identify any reference to previously mentioned subjects and replace it with the specific context. 
Do not add new information or fabricate the subject. 
If the input question references a prior entity (e.g., 'he' or 'it'), replace it with the full entity name from the history.
Keep the final output concise and clearly tied to the previous conversation.\n
"""

# Retriever
MODEL_RERANK = os.getenv("MODEL_RERANK", "ms-marco-MiniLM-L-12-v2")
SEARCH_KWARGS = {'k': 25, 'score_threshold': 0.1, 'sorted': True}
SEARCH_TYPE = "similarity_score_threshold"

# Vector database - Using relative paths
SYSTEM_DATABASE = os.getenv("SYSTEM_DATABASE", "./vectorstores/db_faiss")
USER_DATABASE = os.getenv("USER_DATABASE", "./vectorstores/db_faiss_for_user")

SYSTEM_DOCUMENT = os.getenv("SYSTEM_DOCUMENT", "./data/data_system")
USER_DOCUMENT = os.getenv("USER_DOCUMENT", "./data/data_user")

# Load data
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 1000))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 200))

# Postgresql for memory storing
DATABASE = os.getenv("DATABASE", 'rag')
HOST = os.getenv("HOST", 'localhost')
PORT = os.getenv("PORT", '5432')
USER = os.getenv("USER", 'postgres')
PASSWORD = os.getenv("PASSWORD", '12345678')

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Free embedding alternatives
USE_FREE_EMBEDDINGS = os.getenv("USE_FREE_EMBEDDINGS", "false").lower() == "true"
FREE_EMBEDDING_MODEL = os.getenv("FREE_EMBEDDING_MODEL", "all-MiniLM-L6-v2")

# Warning messages for API configuration
if not OPENAI_API_KEY and not USE_FREE_EMBEDDINGS and not USE_GEMINI:
    print("⚠️ Warning: No API keys found. Options:")
    print("  1. Set OPENAI_API_KEY for OpenAI models")
    print("  2. Set GOOGLE_API_KEY and USE_GEMINI=true for free Gemini models") 
    print("  3. Set USE_FREE_EMBEDDINGS=true for free embeddings only")

if USE_GEMINI and not GOOGLE_API_KEY:
    print("⚠️ Warning: USE_GEMINI=true but no GOOGLE_API_KEY found!")
    print("  Get your free API key at: https://ai.google.dev/gemini-api/docs/api-key")

if USE_GEMINI and GOOGLE_API_KEY:
    print("✅ Using Gemini API with model:", GEMINI_MODEL)
