## Kiến trúc Single Agent: Tổng quan, thiết kế, và tính ứng dụng

### 1) Single Agent là gì?
Single Agent là mô hình trong đó một Agent trung tâm đảm nhiệm toàn bộ việc tiếp nhận yêu cầu, lập luận (reasoning), quyết định (tool selection), thực thi (tool execution) và tổng hợp kết quả để phản hồi người dùng. Thay vì nhiều Agent với vai trò chuyên biệt (multi‑agent), Single Agent tập trung hoá điều phối giúp đơn giản hoá triển khai, quan sát và kiểm soát hành vi.

- **Đặc trưng**:
  - Một điểm điều phối duy nhất: dễ audit, dễ logging/tracing.
  - Mở rộng theo hướng “gắn thêm tool”: RAG, API, Database, Filesystem, v.v.
  - Quản trị rủi ro, bảo mật và giới hạn dễ hơn (một nơi kiểm soát).
- **Khi nào dùng**:
  - Bài toán khép kín với số lượng năng lực (tools) hạn chế đến trung bình.
  - Nhu cầu kiểm soát chất lượng/chi phí cao (ít “tác tử” chạy tự do).
  - Muốn MVP nhanh, dễ triển khai, dễ vận hành.
- **Khi ít phù hợp**: Quy trình phức tạp, đa nhiệm song song, cần vai trò chuyên sâu độc lập hoặc cần scaling theo chiều ngang nhiều “chuyên gia”.

### 2) Các thành phần chính trong demo
- **LLM Orchestrator (OpenAI Chat Completions)**: Là “bộ não” giao tiếp với người dùng, chọn tool, và tổng hợp kết quả. Agent cung cấp danh sách tool schemas (JSON) để LLM tự gọi hàm (function/tool calling).
- **Tools**:
  - RAG (BM25): truy vấn tri thức nội bộ trên corpus cục bộ (rank-bm25). Không cần embeddings, nhanh, phù hợp minh hoạ.
  - Weather (Open‑Meteo): geocoding theo địa danh và lấy dữ liệu thời tiết hiện tại + hourly.
  - Employees (SQLite): CRUD và tìm kiếm nhân viên (partial, case‑insensitive), hỗ trợ thao tác theo ID hoặc tên.
- **UI (Streamlit)**: Giao diện chat, các nút tiện ích (rebuild RAG, seed employees), danh sách ví dụ prompt để bấm và gửi nhanh.

Cấu trúc thư mục (rút gọn):
- `app/agent.py`: Agent trung tâm, mô tả tool schemas, điều phối tool calling.
- `app/tools/rag.py`: Triển khai BM25 search trên `data/corpus`.
- `app/tools/api.py`: Weather tool (geocode + current + hourly).
- `app/tools/employees.py`: Employees SQLite CRUD/search.
- `app/utils/llm.py`: Khởi tạo OpenAI client, quản lý model.
- `streamlit_app.py`: Ứng dụng Streamlit.
- `data/corpus/`: Tài liệu nội bộ cho RAG.

### 3) Luồng xử lý
1. Người dùng nhập yêu cầu trong UI.
2. Agent xây dựng `messages` và cung cấp `tools` (schema JSON) cho LLM.
3. LLM suy luận và đưa ra `tool_calls` (nếu cần).
4. Agent thực thi tool tương ứng, thu kết quả và đẩy về dưới dạng `role=tool`.
5. LLM tổng hợp và tạo câu trả lời cuối cùng.

Điểm quan trọng:
- Không còn “keyword routing” cứng: LLM tự quyết định khi nào cần gọi tool.
- Nếu thiếu `OPENAI_API_KEY`, Agent phản hồi lỗi rõ ràng để người dùng cấu hình.

### 4) Thiết kế tool schemas (ví dụ rút gọn)
- `rag_search(query: string, k?: number)`
- `weather_lookup(location: string)`
- `employees_add(name: string, birth_year?: number)`
- `employees_list(limit?: number)`
- `employees_search_by_name(keyword: string)`
- `employees_delete_by_id(id: number)`
- `employees_delete_by_name(name: string)`
- `employees_update_by_id(id: number, new_name?: string, new_birth_year?: number)`
- `employees_update_by_name(name: string, new_name?: string, new_birth_year?: number)`

Các schema này đủ mô tả cho LLM: tên hàm, mô tả, tham số, ràng buộc `required`. Cách thiết kế rõ ràng giúp LLM chọn đúng công cụ, truyền đúng tham số.

### 5) RAG với BM25: lý do và vận hành
- BM25 phù hợp demo vì:
  - Không yêu cầu embedding/model ngoài, ít phụ thuộc.
  - Tính minh bạch cao (bag-of-words ranking), dễ kiểm thử với corpus nhỏ.
- Cơ chế:
  - Tải corpus từ `data/corpus`, tokenize đơn giản, khởi tạo `BM25Okapi`.
  - Truy vấn: tokenize query, chấm điểm BM25, lấy top‑k đoạn văn bản.
  - Dùng nội dung tìm thấy làm ngữ cảnh để LLM trả lời.

### 6) Weather tool: geocode + current + hourly
- Geocoding qua Open‑Meteo, lấy `latitude/longitude` theo tên địa danh.
- Gọi forecast để lấy `current_weather` và `hourly` (24h tiếp theo) gồm nhiệt độ, độ ẩm, mưa.
- Trả ra cấu trúc JSON gọn, UI (hoặc Agent) có thể tóm tắt dễ dàng.

### 7) Employees tool: CRUD và search
- Bảng `employees(id, name, birth_year)` với index trên `name`.
- Hỗ trợ:
  - Thêm: tên, năm sinh (tuỳ chọn).
  - Liệt kê: giới hạn số bản ghi, sắp xếp mới nhất.
  - Tìm theo tên: partial, không phân biệt hoa thường.
  - Xoá: theo ID hoặc tên (bản ghi khớp mới nhất khi xoá theo tên).
  - Sửa: theo ID hoặc theo tên (bản ghi khớp mới nhất), cập nhật tên và/hoặc năm sinh.

### 8) Triển khai và vận hành
- Cấu hình: `.env` với `OPENAI_API_KEY`, `SQLITE_PATH`, `RAG_CORPUS_DIR`.
- Cài đặt: `pip install -r requirements.txt`.
- Chạy: `streamlit run streamlit_app.py`.
- Seed dữ liệu: sidebar có nút "Seed Demo Employees".

### 9) Tính ứng dụng thực tế
- Single Agent rất phù hợp các ứng dụng:
  - Trợ lý nội bộ doanh nghiệp: tích hợp tri thức (RAG), hệ thống nghiệp vụ (API/DB), chuẩn hoá câu trả lời.
  - Trợ lý vận hành: truy vấn metrics (API), ghi nhật ký (DB), tham chiếu SOP (RAG).
  - Công cụ tác vụ đa bước đơn giản: điền form, cập nhật DB, tổng hợp báo cáo ngắn.
- Lợi ích:
  - Tốc độ triển khai nhanh; quản trị chi phí tối ưu.
  - Dễ mở rộng tool mà không cần thay đổi nhiều logic điều phối.
  - Dễ kiểm soát bảo mật và quyền truy cập (một điểm kiểm soát).

### 10) Mở rộng trong tương lai
- Bổ sung xác thực/ủy quyền cho từng tool.
- Logging/tracing chi tiết (OpenTelemetry) và lưu history truy vấn.
- Bộ nhớ dài hạn (vector/relational) cho session user.
- RAG nâng cao (re‑ranking, chunking, trích dẫn, cache).
- Guardrails đầu vào/đầu ra (PII redaction, safety classifier).

### 11) Ví dụ câu hỏi đề xuất
- "Thời tiết ở Đà Nẵng"
- "Hiển thị danh sách nhân viên"
- "Thêm nhân viên Nguyễn Văn A sinh năm 1990"
- "Xóa nhân viên ID 4" hoặc "Xóa nhân viên Phạm Văn C"
- "Sửa nhân viên Lê Quốc An thành sinh năm 2002"
- "Single Agent hoạt động thế nào?"
