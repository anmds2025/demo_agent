import os
import json
from typing import Any, Dict, List

from app.utils.llm import get_openai_client, get_chat_model
from app.tools.rag import RAGTool
from app.tools.api import WeatherTool
from app.tools.employees import EmployeesDB


class Agent:
	def __init__(self) -> None:
		self.weather = WeatherTool()
		self.rag = RAGTool()
		self.employees = EmployeesDB()
		# LLM client may require API key; handle gracefully
		self.client = None
		self.model = get_chat_model()
		try:
			self.client = get_openai_client()
		except Exception as e:
			self.client = None
			self._init_error = str(e)
		else:
			self._init_error = None

	def _tool_schemas(self) -> List[Dict[str, Any]]:
		return [
			{ "type": "function", "function": {
				"name": "rag_search",
				"description": "Tìm kiếm tri thức nội bộ bằng BM25, trả về các đoạn liên quan",
				"parameters": {"type": "object", "properties": {"query": {"type": "string"}, "k": {"type": "integer", "default": 4}}, "required": ["query"]}
			}},
			{ "type": "function", "function": {
				"name": "weather_lookup",
				"description": "Lấy thời tiết hiện tại và hourly theo địa điểm (Open‑Meteo)",
				"parameters": {"type": "object", "properties": {"location": {"type": "string"}}, "required": ["location"]}
			}},
			{ "type": "function", "function": {
				"name": "employees_add",
				"description": "Thêm nhân viên (name, birth_year)",
				"parameters": {"type": "object", "properties": {"name": {"type": "string"}, "birth_year": {"type": "integer"}}, "required": ["name"]}
			}},
			{ "type": "function", "function": {
				"name": "employees_list",
				"description": "Hiển thị danh sách nhân viên",
				"parameters": {"type": "object", "properties": {"limit": {"type": "integer", "default": 50}}}
			}},
			{ "type": "function", "function": {
				"name": "employees_search_by_name",
				"description": "Tìm nhân viên theo tên (partial, case-insensitive)",
				"parameters": {"type": "object", "properties": {"keyword": {"type": "string"}}, "required": ["keyword"]}
			}},
			{ "type": "function", "function": {
				"name": "employees_delete_by_id",
				"description": "Xoá nhân viên theo ID",
				"parameters": {"type": "object", "properties": {"id": {"type": "integer"}}, "required": ["id"]}
			}},
			{ "type": "function", "function": {
				"name": "employees_delete_by_name",
				"description": "Xoá nhân viên theo tên (partial, case-insensitive; xoá bản ghi khớp mới nhất)",
				"parameters": {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]}
			}},
			{ "type": "function", "function": {
				"name": "employees_update_by_id",
				"description": "Sửa nhân viên theo ID",
				"parameters": {"type": "object", "properties": {"id": {"type": "integer"}, "new_name": {"type": "string"}, "new_birth_year": {"type": "integer"}}, "required": ["id"]}
			}},
			{ "type": "function", "function": {
				"name": "employees_update_by_name",
				"description": "Sửa nhân viên theo tên (partial, case-insensitive; cập nhật bản ghi khớp mới nhất)",
				"parameters": {"type": "object", "properties": {"name": {"type": "string"}, "new_name": {"type": "string"}, "new_birth_year": {"type": "integer"}}, "required": ["name"]}
			}},
		]

	def _call_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
		if name == "rag_search":
			query = arguments.get("query", "")
			k = int(arguments.get("k", 4))
			return {"results": self.rag.search(query, k)}
		elif name == "weather_lookup":
			location = arguments.get("location", "")
			return self.weather.lookup(location)
		elif name == "employees_add":
			return {"employee": self.employees.add(arguments.get("name", ""), arguments.get("birth_year"))}
		elif name == "employees_list":
			return {"employees": self.employees.list(int(arguments.get("limit", 50)))}
		elif name == "employees_search_by_name":
			return {"employees": self.employees.search_by_name(arguments.get("keyword", ""))}
		elif name == "employees_delete_by_id":
			return self.employees.delete_by_id(int(arguments.get("id", 0)))
		elif name == "employees_delete_by_name":
			return self.employees.delete_by_name(arguments.get("name", ""))
		elif name == "employees_update_by_id":
			return self.employees.update_by_id(int(arguments.get("id", 0)), arguments.get("new_name"), arguments.get("new_birth_year"))
		elif name == "employees_update_by_name":
			return self.employees.update_by_name(arguments.get("name", ""), arguments.get("new_name"), arguments.get("new_birth_year"))
		else:
			return {"error": f"Unknown tool {name}"}

	def run(self, user_input: str) -> Dict[str, Any]:
		if self.client is None:
			return {"final_answer": f"Lỗi cấu hình: {self._init_error}. Vui lòng đặt OPENAI_API_KEY trong .env để sử dụng Agent."}
		messages: List[Dict[str, Any]] = [
			{"role": "system", "content": (
				"Bạn là một Single Agent có thể gọi tools khi cần. "
				"Bạn nên tự quyết định khi nào cần truy vấn RAG, thời tiết, hay thao tác Employees. "
				"Khi đã có kết quả, tổng hợp trả lời ngắn gọn, rõ ràng bằng tiếng Việt."
			)},
			{"role": "user", "content": user_input},
		]
		tool_calls_info: List[Dict[str, Any]] = []
		response = self.client.chat.completions.create(
			model=self.model,
			messages=messages,
			tools=self._tool_schemas(),
			temperature=0.2,
		)
		choice = response.choices[0]
		tool_calls = getattr(choice.message, "tool_calls", None) or []
		while tool_calls:
			messages.append({"role": "assistant", "tool_calls": [tc.model_dump() for tc in tool_calls]})
			for call in tool_calls:
				fn = call.function
				name = fn.name
				args = json.loads(fn.arguments or "{}")
				result = self._call_tool(name, args)
				tool_calls_info.append({"name": name, "arguments": args, "result": result})
				messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(result, ensure_ascii=False)})
			response = self.client.chat.completions.create(model=self.model, messages=messages)
			choice = response.choices[0]
			tool_calls = getattr(choice.message, "tool_calls", None) or []
		final_text = choice.message.content or ""
		return {"final_answer": final_text}

	def rebuild_rag_index(self) -> None:
		self.rag.rebuild_index()

	def seed_demo_employees(self) -> int:
		return self.employees.seed_demo()
