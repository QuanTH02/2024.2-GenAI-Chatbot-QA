import os
import requests
import streamlit as st
import time
#import sys
from api.database.database import SQLDatabase
from api.services.vectorstore_faiss import VectorStore
# Thêm thư mục mẹ vào sys.path
#sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import module từ thư mục mẹ

sql_conn = SQLDatabase()
sender = ['human', 'ai']


SYSTEM_URL = "http://127.0.0.1:8000/get_answer/"
USER_URL = "http://127.0.0.1:8000/get_answer_about_users_data/"
USER_RETRIEVER = "http://127.0.0.1:8000/get_retriever/"


def response_generator(text):
    for word in text.strip():
        yield word + ""
        time.sleep(0.01)


def handler_input(question: str, conversation_id: str, user_id: str, url):
    data = {
        "question": question,
        "conversation_id": int(conversation_id),  # Ensure it's integer
        "user_id": int(user_id)  # Ensure it's integer
    }
    # print(f"🔍 DEBUG: Sending request to {url}")
    # print(f"📝 DEBUG: Data = {data}")
    
    # try:
    print("Data: ", data)
    print("Sending request to ", url)
    response = requests.post(url=url, json=data, stream=True, timeout=30)
    print("Response: ", response.text)
    print(f"📡 DEBUG: Response status = {response.status_code}")
    
    if response.status_code == 200:
        for chunk in response.iter_content(chunk_size=1024, decode_unicode=True):
            if chunk:  # Only yield non-empty chunks
                yield chunk
    else:
        error_text = f"❌ API Error: {response.status_code} - {response.reason}"
        try:
            error_detail = response.text
            if error_detail:
                error_text += f"\nDetails: {error_detail}"
        except:
            pass
        yield error_text
            
    # except requests.exceptions.Timeout:
    #     yield "⏰ Request timeout - API server may be slow or not responding"
    # except requests.exceptions.ConnectionError:
    #     yield "🔌 Connection error - Make sure FastAPI server is running on http://127.0.0.1:8000"
    # except Exception as e:
    #     yield f"💥 Unexpected error: {str(e)}"


def get_retriever(user_id: str):
    data = {
        "user_id": user_id
    }
    try:
        # Gửi yêu cầu POST đến endpoint FastAPI
        response = requests.post(url=USER_RETRIEVER, json=data)
        if response.status_code == 200:
            # Trả về nội dung phản hồi
            return response.json()
        else:
            # Nếu có lỗi, trả về thông báo lỗi
            return f"Error {response.status_code}: {response.text}"
    except Exception as e:
        return f"Error: {str(e)}"


# Màn hình đăng nhập
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False

if not st.session_state["authenticated"]:
    st.title("Login to access the chat")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        # Lấy mật khẩu từ cơ sở dữ liệu dựa trên username
        stored_password = sql_conn.get_password_of_user(username)

        # Kiểm tra nếu mật khẩu đúng
        if stored_password and stored_password == password:
            st.session_state["authenticated"] = True
            st.session_state["user_name"] = username
            st.success("Login successful! Welcome to the chat application.")
            st.rerun()
        else:
            st.error("Invalid username or password. Please try again.")

# Nếu người dùng đã đăng nhập thành công, hiển thị giao diện chat
if st.session_state["authenticated"]:
    st.set_page_config(
        page_title="Healthcare Consultant AI",
        page_icon="🏥",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Header with healthcare branding
    st.markdown("""
    <div style="background: linear-gradient(90deg, #4CAF50, #2E7D32); padding: 1rem; border-radius: 10px; margin-bottom: 2rem;">
        <h1 style="color: white; text-align: center; margin: 0;">
            🏥 Healthcare Consultant AI
        </h1>
        <p style="color: white; text-align: center; margin: 0; opacity: 0.9;">
            Your AI-powered health information assistant
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Lấy ID user từ tên user
    st.session_state['user_id'] = sql_conn.get_userid_from_username(st.session_state["user_name"])
    user_id = st.session_state['user_id']
    # Lấy danh sách các phiên hội thoại từ cả System và User Data
    conversations_system = sql_conn.get_conversation_session_system(st.session_state["user_id"])
    conversations_user = sql_conn.get_conversation_session_user(st.session_state["user_id"])

    system_conversation_list = [i[0] for i in conversations_system]
    user_conversation_list = [i[0] for i in conversations_user]

    # Thêm menu chọn Conversation vào sidebar dưới dạng danh sách các nút
    with st.sidebar:
        st.info("Nice to meet you.", icon=":material/sentiment_satisfied:")
        # 📁 Upload File Section
        st.header("📁 Upload Your Documents")
        st.markdown("*Upload file để hỏi đáp dựa trên nội dung file*")
        
        uploaded_file = st.file_uploader(
            "Chọn file để upload", 
            type=["pdf", "txt", "docx"],
            help="Hỗ trợ file PDF, TXT, DOCX"
        )

        if uploaded_file is not None:
            # Hiển thị thông tin file
            st.info(f"📄 **File:** {uploaded_file.name}")
            st.info(f"📊 **Size:** {uploaded_file.size / 1024:.1f} KB")
            
            if st.button("🚀 Upload File", use_container_width=True):
                upload_file_endpoint = "http://127.0.0.1:8000/upload_file/"
                
                with st.spinner("Đang upload file..."):
                    try:
                        # Chuẩn bị file và data
                        files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                        data = {"user_id": str(st.session_state["user_id"])}

                        # Gửi request
                        response = requests.post(upload_file_endpoint, files=files, data=data)

                        if response.status_code == 200:
                            result = response.json()
                            st.success(f"✅ {result['message']}")
                            st.info(f"📊 Tạo được {result['chunks_created']} chunks")
                            st.rerun()
                        else:
                            st.error(f"❌ Upload failed: {response.text}")
                    except Exception as e:
                        st.error(f"❌ Lỗi: {str(e)}")

        # 📋 Danh sách file đã upload
        st.markdown("---")
        st.header("📋 Files Đã Upload")
        
        try:
            # Gọi API lấy danh sách file
            files_response = requests.get(f"http://127.0.0.1:8000/get_user_files/{st.session_state['user_id']}")
            
            if files_response.status_code == 200:
                files_data = files_response.json()
                files = files_data.get('files', [])
                
                if files:
                    st.success(f"📁 Tổng cộng: {len(files)} file(s)")
                    
                    for i, file_info in enumerate(files):
                        col1, col2 = st.columns([3, 1])
                        with col1:
                            st.write(f"📄 **{file_info['filename']}**")
                            st.caption(f"Size: {file_info['size_mb']} MB")
                        with col2:
                            if st.button("🗑️", key=f"delete_{i}", help="Xóa file"):
                                # TODO: Implement delete functionality
                                st.warning("Chức năng xóa file sẽ được thêm sau")
                else:
                    st.info("📭 Chưa có file nào được upload")
            else:
                st.error("❌ Không thể lấy danh sách file")
        except Exception as e:
            st.error(f"❌ Lỗi khi lấy danh sách file: {str(e)}")

        # Thêm tùy chọn để tạo cuộc hội thoại mới
        st.header(":green-background[**Create New Conversation:**]")
        if st.button("Create New Conversation"):
            st.session_state["create_new_conversation"] = True

        # Nếu nhấn nút "Create New Conversation", hiển thị hộp nhập để người dùng nhập tên hội thoại
        if "create_new_conversation" in st.session_state and st.session_state["create_new_conversation"]:
            conversation_name = st.text_input("Enter the name of the new conversation:")

            # Chọn loại conversation
            conversation_type = st.radio(
                "Select Conversation Type:",
                ("Chat with System", "Chat with User Data"),
                key="conversation_type_radio"
            )

            if st.button("Submit"):
                if conversation_name:
                    # Tạo một phiên hội thoại mới với loại conversation đã chọn
                    is_user_data = True if conversation_type == "Chat with User Data" else False
                    new_conversation_id = sql_conn.create_conversation(conversation_name, st.session_state["user_id"], is_user_data)
                    st.success(f"New conversation '{conversation_name}' created successfully!")
                    st.session_state["create_new_conversation"] = False
                    # Tự động chọn conversation vừa tạo
                    st.session_state["selected_conversation_id"] = new_conversation_id
                else:
                    st.warning("Conversation name cannot be empty.")
                st.rerun()

        st.header(":green-background[**All Conversations:**]", divider='orange')

        # Nhóm "System chat"
        st.subheader(":green-background[**Conversation with system:**]")
        if conversations_system:
            # Duyệt qua toàn bộ danh sách hội thoại với System và hiển thị dưới dạng nút
            for conv in conversations_system:
                if st.button(f"{conv[1]}", icon=":material/chat:", key=f"system_{conv[0]}", use_container_width= True):
                    st.session_state["selected_conversation_id"] = conv[0]
                    # st.experimental_rerun()  # Làm mới giao diện khi chọn một conversation
        else:
            st.warning("No system conversation sessions available.")

        # Nhóm "User's data chat"
        st.subheader(":green-background[**Conversation with your documents:**]")
        if conversations_user:
            # Lấy db Faiss của user
            user_retriever = get_retriever(st.session_state["user_id"])
            if user_retriever == "None":
                st.warning("Look like you have not uploaded any documents yet! Please upload your documents first!")

            # Duyệt qua toàn bộ danh sách hội thoại với User Data và hiển thị dưới dạng nút
            for conv in conversations_user:
                if st.button(f"{conv[1]}", icon=":material/chat:", key=f"user_{conv[0]}", use_container_width=True):
                    st.session_state["selected_conversation_id"] = conv[0]
                    # st.experimental_rerun()  # Làm mới giao diện khi chọn một conversation
        else:
            st.warning("No user data conversation sessions available.")

    # 🎯 Chat Type Selection
    st.markdown("### 🎯 Chọn Loại Chat")
    chat_tab1, chat_tab2 = st.tabs(["🏥 Chat với AI Y tế", "📄 Chat với File Upload"])
    
    with chat_tab1:
        st.info("💬 **Chat với AI Y tế**: Hỏi đáp về kiến thức y tế chung, thuốc, sức khỏe")
        chat_type = "system"
        
    with chat_tab2:
        st.info("📄 **Chat với File Upload**: Hỏi đáp dựa trên nội dung file bạn đã upload")
        chat_type = "user_file"
        
        # Kiểm tra xem user có file nào không
        try:
            files_response = requests.get(f"http://127.0.0.1:8000/get_user_files/{st.session_state['user_id']}")
            if files_response.status_code == 200:
                files_data = files_response.json()
                files = files_data.get('files', [])
                if not files:
                    st.warning("⚠️ Bạn chưa upload file nào. Hãy upload file ở sidebar trước!")
                else:
                    st.success(f"✅ Đã có {len(files)} file(s) để chat")
        except:
            st.error("❌ Không thể kiểm tra file")

    # Hiển thị lịch sử hội thoại của phiên đã chọn
    try:
        if "messages" not in st.session_state:
            st.session_state.messages = []

        # Hiển thị conversation hiện tại
        if "selected_conversation_id" in st.session_state:
            # Tìm tên conversation
            selected_conv_name = "Unknown"
            for conv in conversations_system + conversations_user:
                if conv[0] == st.session_state["selected_conversation_id"]:
                    selected_conv_name = conv[1]
                    break
            
            st.info(f"Current conversation: **{selected_conv_name}**", icon="💬")
            
            chat_history = sql_conn.get_chat_history(st.session_state["selected_conversation_id"])
            st.session_state.messages = []
            # Cập nhật tin nhắn vào session_state.messages nếu có lịch sử
            if chat_history:
                st.session_state.messages = [
                    {"role": "user" if sender == "human" else "assistant", "output": message}
                    for sender, message in chat_history
                ]
        else:
            st.info("Please select a conversation from the sidebar to start chatting!", icon="👈")
            
            # Quick health topic buttons when no conversation is selected
            st.markdown("### 🏥 Quick Health Topics")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                if st.button("💊 Medications", use_container_width=True):
                    st.session_state["quick_question"] = "What should I know about medication safety and interactions?"
            with col2:
                if st.button("❤️ Heart Health", use_container_width=True):
                    st.session_state["quick_question"] = "What are the key factors for maintaining heart health?"
            with col3:
                if st.button("🩺 Preventive Care", use_container_width=True):
                    st.session_state["quick_question"] = "What health screenings should I get and when?"
            with col4:
                if st.button("🚨 Emergency Signs", use_container_width=True):
                    st.session_state["quick_question"] = "What are the warning signs that require immediate medical attention?"
                    
            # Display health tips
            st.markdown("### 💡 Daily Health Tips")
            health_tips = [
                "🚶‍♀️ Aim for at least 30 minutes of physical activity daily",
                "🥗 Include 5 servings of fruits and vegetables in your diet",
                "💧 Stay hydrated with 8 glasses of water daily",
                "😴 Get 7-9 hours of quality sleep each night",
                "🧘‍♀️ Practice stress management techniques like meditation",
                "🚭 Avoid smoking and limit alcohol consumption",
                "🏥 Schedule regular check-ups with your healthcare provider"
            ]
            
            import random
            daily_tip = random.choice(health_tips)
            st.info(f"**Today's Health Tip**: {daily_tip}", icon="💡")

        # Hiển thị các tin nhắn trong phiên hội thoại đã chọn
        if "messages" in st.session_state:
            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    st.markdown(message["output"])

            # Gửi tin nhắn mới trong giao diện chat
        if prompt := st.chat_input("What do you want to know?"):
            # Kiểm tra nếu có conversation được chọn
            if "selected_conversation_id" not in st.session_state:
                st.warning("Please choose a conversation or create one!")
            else:
                st.chat_message("user").markdown(prompt)
                st.session_state.messages.append({"role": "user", "output": prompt})

                with st.chat_message("assistant"):
                    assistant_message = st.empty()
                    
                    # Xác định endpoint dựa trên tab được chọn
                    conv_id = st.session_state["selected_conversation_id"]
                    print(f"🔍 DEBUG: Selected conversation ID = {conv_id}")
                    print(f"🔍 DEBUG: Chat type = {chat_type}")
                    
                    # Sử dụng endpoint dựa trên loại chat được chọn trong tab
                    if chat_type == "system":
                        print("✅ DEBUG: Using System AI endpoint")
                        response_stream = handler_input(prompt, conv_id, user_id, SYSTEM_URL)
                    elif chat_type == "user_file":
                        print("✅ DEBUG: Using User File endpoint")
                        response_stream = handler_input(prompt, conv_id, user_id, USER_URL)
                    else:
                        st.error("❌ Vui lòng chọn loại chat!")
                        st.stop()

                    # Stream and display the assistant's response
                    output = ""
                    for token in response_stream:
                        output += token
                        assistant_message.markdown(output)
                        time.sleep(0.01)
                    st.session_state.messages.append({"role": "assistant", "output": output})
                    
                    # Lưu chat history vào database
                    if not output.startswith("Error:"):
                        sql_conn.insert_chat(st.session_state["selected_conversation_id"], sender[0], prompt)
                        sql_conn.insert_chat(st.session_state["selected_conversation_id"], sender[1], output)

    except Exception as e:
        st.error(f"An error occurred: {str(e)}")
        st.warning("Please choose a conversation or create one!")


