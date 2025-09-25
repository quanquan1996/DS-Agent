# api_server.py
import os
import json
import asyncio
from fastapi import FastAPI
from fastapi.responses import StreamingResponse, FileResponse
from pydantic import BaseModel
from openai import AsyncOpenAI
from typing import Literal, Optional

# --- 1. 配置 ---
app = FastAPI(
    title="Streaming Tool-Use Chat API",
    description="一个通过HTTP接口与能够使用工具的大语言模型进行流式对话的示例",
    version="1.0.0"
)
aclient = AsyncOpenAI(
    api_key=os.environ.get("SILICONFLOW_API_KEY", "xx"),
    base_url="https://api.siliconflow.cn/v1"
)
# --- 2. 定义本地工具 ---
def get_current_weather(location: str, unit: str = "celsius") -> str:
    """获取一个指定地点的当前天气情况"""
    print(f"--- [工具执行] get_current_weather(location='{location}', unit='{unit}') ---")
    if "tokyo" in location.lower():
        result = {"location": "Tokyo", "temperature": "15", "unit": unit, "forecast": "多云"}
    elif "boston" in location.lower():
        result = {"location": "Boston", "temperature": "5", "unit": unit, "forecast": "小雨"}
    elif "beijing" in location.lower():
        result = {"location": "Beijing", "temperature": "22", "unit": unit, "forecast": "晴"}
    else:
        result = {"location": location, "error": "未找到该城市的信息"}
    print(f"--- [工具结果] {json.dumps(result)} ---")
    return json.dumps(result)

def control_curtain(action: Literal["open", "close"]) -> str:
    """打开或关闭窗帘"""
    print(f"--- [工具执行] control_curtain(action='{action}') ---")
    status = "已打开" if action == "open" else "已关闭"
    result = {"device": "curtain", "status": status}
    print(f"--- [工具结果] {json.dumps(result)} ---")
    return json.dumps(result)

def control_air_conditioner(action: Literal["on", "off"], temperature: Optional[int] = None) -> str:
    """打开空调并设置温度，或者关闭空调"""
    print(f"--- [工具执行] control_air_conditioner(action='{action}', temperature={temperature}) ---")
    if action == "on":
        if temperature:
            result = {"device": "air_conditioner", "status": "on", "temperature": f"{temperature}°C"}
        else:
            result = {"device": "air_conditioner", "error": "开启空调需要设置一个温度"}
    else: # action == "off"
        result = {"device": "air_conditioner", "status": "off"}
    print(f"--- [工具结果] {json.dumps(result)} ---")
    return json.dumps(result)

def play_music(query: str) -> str:
    """根据文字查询播放音乐"""
    print(f"--- [工具执行] play_music(query='{query}') ---")
    result = {"action": "play_music", "now_playing": query, "status": "模拟播放中..."}
    print(f"--- [工具结果] {json.dumps(result)} ---")
    return json.dumps(result)

def control_lights(location: Literal["卧室", "客厅", "厨房", "厕所"], action: Literal["on", "off"]) -> str:
    """打开或关闭指定位置的灯光"""
    print(f"--- [工具执行] control_lights(location='{location}', action='{action}') ---")
    status = "已打开" if action == "on" else "已关闭"
    result = {"device": "light", "location": location, "status": status}
    print(f"--- [工具结果] {json.dumps(result)} ---")
    return json.dumps(result)


# 将所有可用工具函数映射到字典中
available_tools = {
    "get_current_weather": get_current_weather,
    "control_curtain": control_curtain,
    "control_air_conditioner": control_air_conditioner,
    "play_music": play_music,
    "control_lights": control_lights,
}

# --- 3. 定义工具 Schema ---
tools_definition = [
    {
        "type": "function",
        "function": {
            "name": "get_current_weather",
            "description": "获取一个指定地点的当前天气情况, 使用英文来查询",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {"type": "string", "description": "城市或地区名称(英文)"},
                    "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]},
                },
                "required": ["location"],
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "control_curtain",
            "description": "打开或者关闭窗帘",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {"type": "string", "enum": ["open", "close"], "description": "要执行的操作：'open' 表示打开，'close' 表示关闭"}
                },
                "required": ["action"],
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "control_air_conditioner",
            "description": "控制空调的开关和温度",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {"type": "string", "enum": ["on", "off"], "description": "要执行的操作：'on' 表示开启，'off' 表示关闭"},
                    "temperature": {"type": "integer", "description": "当开启空调时，需要设定的温度值 (摄氏度)"}
                },
                "required": ["action"],
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "play_music",
            "description": "根据用户提供的歌曲名称、歌手或关键词来播放音乐",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "用户想听的音乐的描述，例如歌曲名 '稻香' 或 '周杰伦的歌'"}
                },
                "required": ["query"],
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "control_lights",
            "description": "控制不同房间的灯光开关",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {"type": "string", "enum": ["卧室", "客厅", "厨房", "厕所"], "description": "需要控制灯光的具体位置"},
                    "action": {"type": "string", "enum": ["on", "off"], "description": "要执行的操作：'on' 表示打开，'off' 表示关闭"}
                },
                "required": ["location", "action"],
            }
        }
    }
]


# --- 4. 定义请求体模型 ---
class ChatRequest(BaseModel):
    query: str

# --- 5. 核心逻辑：流式生成器 (与之前版本相同) ---
async def stream_generator(query: str):
    messages = [
        {"role": "system", "content": "你是一个智能家居助手。如果需要，你可以使用工具来控制家电和获取信息以回答用户的问题。"},
        {"role": "user", "content": query}
    ]
    max_tool_calls = 5
    tool_call_count = 0
    while tool_call_count < max_tool_calls:
        try:
            stream = await aclient.chat.completions.create(
                model="deepseek-ai/DeepSeek-V3.1", # 推荐使用 deepseek-chat
                messages=messages,
                tools=tools_definition,
                tool_choice="auto",
                stream=True
            )
        except Exception as e:
            error_message = f"API call failed: {e}"
            yield f"data: {json.dumps({'error': error_message})}\n\n"
            return

        tool_calls_accumulator = []
        finish_reason = None
        async for chunk in stream:
            delta = chunk.choices[0].delta
            finish_reason = chunk.choices[0].finish_reason
            if delta and delta.content:
                yield f"data: {json.dumps({'content': delta.content})}\n\n"
            if delta and delta.tool_calls:
                if not tool_calls_accumulator:
                    yield f"data: {json.dumps({'status': 'tool_call_started'})}\n\n"
                for tool_call_chunk in delta.tool_calls:
                    if tool_call_chunk.index >= len(tool_calls_accumulator):
                        tool_calls_accumulator.append({"id": "", "type": "function", "function": {"name": "", "arguments": ""}})
                    if tool_call_chunk.id:
                        tool_calls_accumulator[tool_call_chunk.index]["id"] = tool_call_chunk.id
                    if tool_call_chunk.function.name:
                        tool_calls_accumulator[tool_call_chunk.index]["function"]["name"] = tool_call_chunk.function.name
                    if tool_call_chunk.function.arguments:
                        tool_calls_accumulator[tool_call_chunk.index]["function"]["arguments"] += tool_call_chunk.function.arguments

        if finish_reason == "tool_calls":
            messages.append({"role": "assistant", "tool_calls": tool_calls_accumulator})
            for tool_call in tool_calls_accumulator:
                function_name = tool_call["function"]["name"]
                # 增加了对空参数的处理
                function_args_str = tool_call["function"]["arguments"]
                try:
                    function_args = json.loads(function_args_str) if function_args_str else {}
                except json.JSONDecodeError:
                    yield f"data: {json.dumps({'error': f'Failed to decode arguments for {function_name}: {function_args_str}'})}\n\n"
                    continue

                yield f"data: {json.dumps({'status': 'executing_tool', 'name': function_name, 'args': function_args})}\n\n"

                function_to_call = available_tools.get(function_name)
                if function_to_call:
                    try:
                        function_response = function_to_call(**function_args)
                        messages.append({"tool_call_id": tool_call["id"], "role": "tool", "name": function_name, "content": function_response})
                    except TypeError as e:
                        # 捕获参数不匹配等错误
                        error_content = f"工具 '{function_name}' 参数错误: {e}. 模型请求的参数是: {function_args}"
                        messages.append({"tool_call_id": tool_call["id"], "role": "tool", "name": function_name, "content": json.dumps({"error": error_content})})

                else:
                    # 如果模型尝试调用一个不存在的函数
                    error_content = f"工具 '{function_name}' 不存在."
                    messages.append({"tool_call_id": tool_call["id"], "role": "tool", "name": function_name, "content": json.dumps({"error": error_content})})


            tool_call_count += 1
            continue
        elif finish_reason == "stop":
            yield f"data: {json.dumps({'status': 'done'})}\n\n"
            break
        else:
            yield f"data: {json.dumps({'error': f'Unexpected finish reason: {finish_reason}'})}\n\n"
            break

# --- 6. 定义 API 路由 ---
@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    return StreamingResponse(stream_generator(request.query), media_type="text/event-stream")

# --- 新增路由：提供 HTML 页面 ---
@app.get("/", include_in_schema=False)
async def read_index():
    # 当用户访问根路径时，返回 index.html 文件
    return FileResponse('index.html')

# --- 7. 启动服务器 ---
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)