import os
import streamlit as st
from dotenv import load_dotenv

from app.agent import Agent

load_dotenv()

st.set_page_config(page_title="Single Agent Multi-Tool Demo", page_icon="🤖", layout="wide")

if "agent" not in st.session_state:
	st.session_state.agent = Agent()

# Process any pending example query exactly once
pending_query = st.session_state.get("pending_query")
if pending_query:
	st.session_state.messages = st.session_state.get("messages", [])
	st.session_state.messages.append({"role": "user", "content": pending_query})
	with st.chat_message("user"):
		st.markdown(pending_query)
	with st.chat_message("assistant"):
		with st.spinner("Đang suy nghĩ và có thể gọi tools..."):
			result = st.session_state.agent.run(pending_query)
			final_text = result.get("final_answer", "(no response)")
			tool_calls = result.get("tool_calls", [])
			if tool_calls:
				st.caption("Tool calls")
				st.json(tool_calls)
			st.markdown(final_text)
	st.session_state.messages.append({"role": "assistant", "content": final_text})
	st.session_state.pending_query = None
	# Do NOT stop; continue to render full UI

# Sidebar: Usage Guide
st.sidebar.title("📋 Hướng dẫn sử dụng")
openai_key = os.getenv("OPENAI_API_KEY", "")
if not openai_key:
	st.sidebar.warning("Chưa cấu hình OPENAI_API_KEY – Chat/Agent có thể không hoạt động.")

st.sidebar.markdown(
	"""
	### 🔎 Tra cứu RAG (BM25)
	Tìm kiến thức nội bộ trên corpus cục bộ.

	Ví dụ: `Single Agent hoạt động thế nào?`

	### 🌤️ Thời tiết (Open‑Meteo)
	Tra cứu thời tiết theo địa danh (VN).

	Ví dụ: `Thời tiết ở Hà Nội`

	### 🗄️ Cơ sở dữ liệu (thống kê)
	Hỏi các số liệu đơn giản về nhân sự.

	Ví dụ: `Tổng số nhân viên`

	### 👥 Quản lý nhân viên (SQLite)
	- Thêm: `Thêm nhân viên Nguyễn Văn A sinh năm 1990`
	- Liệt kê: `Danh sách nhân viên`
	- Xoá theo ID: `Xóa nhân viên ID 1`
	- Xoá theo tên: `Xóa nhân viên Phạm Văn C`
	- Sửa theo ID: `Sửa nhân viên ID 2 thành Nguyễn Văn C sinh năm 1993`
	- Sửa theo tên: `Sửa nhân viên Lê Quốc An thành sinh năm 2002`
	- Tìm theo tên: `Tìm nhân viên Lê`
	"""
)

col1, _ = st.columns([3, 2])
with col1:
	st.title("Single Agent Demo: RAG (BM25) + Weather + Employees")

st.markdown("**Ví dụ câu hỏi (click để gửi):**")
examples = [
	"Thời tiết ở Đà Nẵng",
	"Hiển thị danh sách nhân viên",
	"Thêm nhân viên Nguyễn Văn A sinh năm 1990",
	"Xóa nhân viên ID 4",
	"Xóa nhân viên Phạm Văn C",
	"Sửa nhân viên Lê Quốc An thành sinh năm 2002",
	"Single Agent hoạt động thế nào?",
]
cols = st.columns(3)
for i, ex in enumerate(examples):
	if cols[i % 3].button(ex):
		st.session_state.pending_query = ex
		st.rerun()

if "messages" not in st.session_state:
	st.session_state.messages = []

for m in st.session_state.messages:
	with st.chat_message(m["role"]):
		st.markdown(m["content"]) 

user_input = st.chat_input("Nhập câu hỏi hoặc yêu cầu...")
if user_input:
	st.session_state.messages.append({"role": "user", "content": user_input})
	with st.chat_message("user"):
		st.markdown(user_input)

	with st.chat_message("assistant"):
		with st.spinner("Đang suy nghĩ và có thể gọi tools..."):
			result = st.session_state.agent.run(user_input)
			final_text = result.get("final_answer", "(no response)")
			tool_calls = result.get("tool_calls", [])
			if tool_calls:
				st.caption("Tool calls")
				st.json(tool_calls)
			st.markdown(final_text)
	st.session_state.messages.append({"role": "assistant", "content": final_text})
