# 🏥 Healthcare AI Chatbot

A comprehensive healthcare consultant AI chatbot built with **Google Gemini API** (FREE tier), FastAPI, and Streamlit. Features medical knowledge base, medication safety information, and professional healthcare guidance.

## 🌟 Features

- **🆓 FREE Gemini API Integration** - Uses Google's powerful Gemini 2.0 Flash model
- **⚕️ Medical Knowledge Base** - Comprehensive health information and medication safety
- **💬 Multi-turn Conversations** - Context-aware healthcare discussions
- **📁 Document Processing** - Upload and analyze medical PDFs
- **🔐 User Authentication** - Secure user management with PostgreSQL
- **🎯 Healthcare-Optimized Prompts** - Professional medical disclaimers and safety protocols
- **📊 Free Embeddings** - HuggingFace sentence transformers for document search

## 🚀 Quick Start

### Option 1: One-Click Setup (Recommended)
```bash
python setup_free_healthcare_ai.py
```

### Option 2: Manual Setup

1. **Install Dependencies**
```bash
pip install -r requirements.txt
```

2. **Get FREE Gemini API Key**
   - Visit: https://ai.google.dev/gemini-api/docs/api-key
   - Click "Get API key in Google AI Studio"
   - Copy your API key

3. **Configure Environment**
```bash
# Copy template and edit
cp env_template.txt .env
# Add your Gemini API key to .env
```

4. **Setup Database**
```bash
# Install PostgreSQL
# Run database initialization
psql -U postgres -d rag -f database_init.sql
```

5. **Build Knowledge Base**
```bash
python rebuild_knowledge_base_free.py
```

6. **Start Application**
```bash
# Backend
uvicorn api.main:app --reload

# Frontend (new terminal)
streamlit run app.py
```

## 🎯 Gemini API Benefits

### FREE Tier Limits
- **15 requests per minute**
- **1,500 requests per day**
- **1M tokens per minute**
- **No credit card required**

### Supported Models
- `gemini-2.0-flash` (Recommended - fastest)
- `gemini-2.5-flash`
- `gemini-1.5-flash`

## 📋 Configuration

### Environment Variables (.env)
```bash
# RECOMMENDED: Gemini API (FREE)
GOOGLE_API_KEY=your_google_api_key_here
USE_GEMINI=true
GEMINI_MODEL=gemini-2.0-flash

# Alternative: OpenAI API (Paid)
OPENAI_API_KEY=your_openai_api_key_here

# Free Embeddings
USE_FREE_EMBEDDINGS=true
FREE_EMBEDDING_MODEL=all-MiniLM-L6-v2

# Database Configuration
DATABASE=rag
HOST=localhost
PORT=5432
USER=postgres
PASSWORD=12345678
```

## 🏗️ Architecture

```
Healthcare AI Chatbot
├── FastAPI Backend (api/)
│   ├── Main API endpoints
│   ├── Gemini/OpenAI integration
│   ├── PostgreSQL database
│   └── Vector search (FAISS)
├── Streamlit Frontend (app.py)
│   ├── Chat interface
│   ├── Document upload
│   └── User authentication
├── Knowledge Base (data/)
│   ├── Medical conditions
│   ├── Medication safety
│   └── Emergency guidelines
└── Vector Stores (vectorstores/)
    ├── System knowledge
    └── User documents
```

## 🔧 API Endpoints

### Chat Endpoints
- `POST /chat_with_system` - Chat with medical knowledge
- `POST /chat_with_user_data` - Chat with uploaded documents

### User Management
- `POST /register` - User registration
- `POST /login` - User authentication
- `GET /conversations/{user_id}` - Get user conversations

### Document Management
- `POST /upload_file` - Upload medical documents
- `GET /files/{user_id}` - List user files

## 📚 Knowledge Base

### Medical Conditions
- Cardiovascular diseases
- Respiratory conditions
- Mental health disorders
- Preventive care guidelines
- Emergency symptoms

### Medication Safety
- Drug information
- Interactions and contraindications
- Dosage guidelines
- Storage and disposal

## 🔒 Safety Features

- **Professional Disclaimers** - Clear medical advice limitations
- **Emergency Recognition** - Immediate care recommendations
- **Healthcare Referrals** - Guidance to appropriate professionals
- **Safety Protocols** - Contraindication warnings

## 🎨 User Interface

### Chat Features
- Real-time streaming responses
- Conversation history
- Quick health topic buttons
- Daily health tips

### Document Processing
- PDF upload and analysis
- Context-aware responses
- File management

## 🛠️ Troubleshooting

### Common Issues

1. **Gemini API Quota Exceeded**
   ```bash
   # Check your usage at: https://ai.google.dev/gemini-api/docs/rate-limits
   # Wait for quota reset or switch to OpenAI
   ```

2. **Database Connection Issues**
   ```bash
   # Check PostgreSQL status
   pg_ctl status
   # Restart if needed
   pg_ctl restart
   ```

3. **Knowledge Base Not Loading**
   ```bash
   # Rebuild knowledge base
   python rebuild_knowledge_base_free.py
   ```

## 📈 Performance

### Gemini vs OpenAI
- **Speed**: Gemini 2.0 Flash is optimized for speed
- **Cost**: Gemini FREE tier vs OpenAI paid
- **Quality**: Comparable performance for medical queries
- **Limits**: 1,500 requests/day (sufficient for demos)

## 🧪 Testing

### Default Test Users
- **Admin**: `admin` / `admin123`
- **Test User**: `testuser` / `test123`

### Test Scenarios
1. General health questions
2. Medication safety queries
3. Emergency symptom recognition
4. PDF document analysis
5. Multi-turn conversations

## 🔮 Future Enhancements

- [ ] Voice integration
- [ ] Image analysis (medical scans)
- [ ] Appointment scheduling
- [ ] Symptom checker
- [ ] Multilingual support

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Commit changes
4. Submit pull request

## 📄 License

This project is for educational purposes only. Not intended for actual medical diagnosis or treatment.

## ⚕️ Medical Disclaimer

**IMPORTANT**: This AI chatbot is for educational and informational purposes only. It does not provide medical advice, diagnosis, or treatment. Always consult qualified healthcare professionals for medical guidance.

---

### 🔗 Useful Links

- [Gemini API Documentation](https://ai.google.dev/gemini-api/docs)
- [Google AI Studio](https://ai.google.dev/aistudio)
- [Gemini Pricing](https://ai.google.dev/gemini-api/docs/pricing)
- [Rate Limits](https://ai.google.dev/gemini-api/docs/rate-limits)

**Built with ❤️ for healthcare education and demonstration purposes.**