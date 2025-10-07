## Kiến trúc Single Agent và Demo Multi-Tool (RAG, API, Database)

### Mục tiêu
- Trình bày kiến trúc Single Agent (1 Agent trung tâm) tương tác với nhiều công cụ (tools) như: RAG (tìm kiếm tri thức), API (thời tiết), Database (SQLite notes).
- Cung cấp 1 project Python có thể chạy trên Streamlit để test. Sử dụng `OPENAI_API_KEY`.

### Kiến trúc Single Agent (Tổng quan)
- **Single Agent**: Một thành phần trung tâm (Agent) điều phối, hiểu yêu cầu người dùng và quyết định gọi tool nào để hoàn thành nhiệm vụ.
- **Tools**:
  - **RAG Tool**: Tìm kiếm trên tập tài liệu cục bộ bằng embeddings + FAISS, trả về các đoạn văn bản liên quan.
  - **API Tool**: Gọi dịch vụ Open‑Meteo (geocoding + weather) để lấy thông tin thời tiết theo địa danh.
  - **Database Tool**: Lưu và truy vấn note trong SQLite (CRUD đơn giản + tìm kiếm LIKE).
- **LLM Orchestrator**: Dùng OpenAI Chat Completions với tool/function calling để: 1) Phân tích ý định, 2) Quyết định gọi tool phù hợp (có thể nhiều tool), 3) Tổng hợp kết quả và phản hồi.

### Luồng hoạt động
1. Người dùng nhập câu hỏi.
2. Agent gửi yêu cầu tới LLM kèm mô tả tools.
3. LLM chọn tool(s) và tham số gọi.
4. Agent thực thi tool tương ứng, thu thập kết quả.
5. Agent gửi kết quả tool lại cho LLM để tổng hợp câu trả lời cuối.

### Thư mục & File chính
- `streamlit_app.py`: UI chat trên Streamlit.
- `app/agent.py`: Orchestrator gọi OpenAI + định nghĩa tool schemas.
- `app/tools/rag.py`: RAG với OpenAI Embeddings + FAISS.
- `app/tools/api.py`: API thời tiết với Open‑Meteo.
- `app/tools/db.py`: SQLite notes CRUD + search.
- `app/utils/llm.py`: Khởi tạo client OpenAI và cấu hình model.
- `data/corpus/`: Tài liệu mẫu để RAG.
- `data/index/`: Nơi lưu FAISS index.
- `data/app.db`: SQLite database.

### Cài đặt & Chạy
1) Yêu cầu Python 3.10+

2) Cài đặt dependencies:
```bash
pip install -r requirements.txt
```

3) Cấu hình môi trường:
- Copy `.env.example` thành `.env` và điền `OPENAI_API_KEY`.

4) Chuẩn bị dữ liệu:
- Có sẵn một vài tài liệu mẫu trong `data/corpus`. Lần đầu chạy, index sẽ được build tự động khi bạn gọi RAG.
- Seed DB notes tuỳ chọn:
```bash
python seed_db.py
```

5) Chạy Streamlit:
```bash
streamlit run streamlit_app.py
```

### Ví dụ prompt để thử
- "Tóm tắt kiến trúc Single Agent và so sánh với Multi-Agent?"
- "Tra cứu thời tiết hôm nay tại Hà Nội"
- "Tạo 1 ghi chú: Mua cà phê vào sáng mai"
- "Tìm kiếm ghi chú chứa từ 'cà phê'"
- "Từ tài liệu trong hệ thống, giải thích RAG hoạt động ra sao?"

### Ghi chú kỹ thuật
- Mặc định dùng `gpt-4o-mini` và `text-embedding-3-small` (có thể đổi qua biến môi trường).
- RAG: chunk đơn giản theo đoạn, lưu FAISS index trên đĩa.
- Tool calling: sử dụng schema JSON cho tham số tool để LLM dễ lập luận.

### Bảo mật & hạn chế
- Tránh đưa `OPENAI_API_KEY` vào client logs.
- Dữ liệu cục bộ không rời khỏi máy ngoại trừ gọi OpenAI API để embed/chat.
- Demo mang tính minh hoạ; hãy kiểm thử và harden trước khi dùng production.
