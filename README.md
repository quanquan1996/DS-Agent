# 智能家居助手 API

一个基于 FastAPI 和 OpenAI 的流式对话智能家居控制系统，支持实时工具调用和设备控制。

## 🌟 功能特性

- **流式对话**: 支持实时流式响应，提供流畅的对话体验
- **工具调用**: 集成多种智能家居控制工具
- **Web界面**: 提供简洁的Web测试界面
- **异步处理**: 基于FastAPI的高性能异步架构
- **多设备支持**: 支持灯光、空调、窗帘、音乐等设备控制

## 🏠 支持的智能家居功能

### 设备控制
- **灯光控制**: 控制卧室、客厅、厨房、厕所的灯光开关
- **空调控制**: 开关空调并设置温度
- **窗帘控制**: 打开或关闭窗帘
- **音乐播放**: 根据歌曲名称或歌手播放音乐

### 信息查询
- **天气查询**: 获取指定城市的当前天气情况

## 🚀 快速开始

### 环境要求

- Python 3.8+
- pip 包管理器

### 安装依赖

```bash
pip install -r requirements.txt
```

### 环境配置

设置 SiliconFlow API 密钥：

```bash
# Windows
set SILICONFLOW_API_KEY=your_api_key_here

# Linux/macOS
export SILICONFLOW_API_KEY=your_api_key_here
```

> **注意**: 如果未设置环境变量，系统将使用默认的API密钥（仅用于测试）

### 启动服务

```bash
python api_server.py
```

服务将在 `http://localhost:8000` 启动

## 📖 使用方法

### Web界面

1. 打开浏览器访问 `http://localhost:8000`
2. 在输入框中输入指令，例如：
   - "打开客厅的灯"
   - "把空调温度设置到26度"
   - "播放周杰伦的歌"
   - "查询北京的天气"
   - "关闭窗帘"

### API调用

#### 发送聊天请求

```bash
curl -X POST "http://localhost:8000/chat" \
     -H "Content-Type: application/json" \
     -d '{"query": "打开客厅的灯"}'
```

#### 响应格式

API返回Server-Sent Events (SSE)格式的流式数据：

```json
data: {"content": "好的，我来为您打开客厅的灯。"}
data: {"status": "tool_call_started"}
data: {"status": "executing_tool", "name": "control_lights", "args": {"location": "客厅", "action": "on"}}
data: {"content": "客厅的灯已经打开了。"}
data: {"status": "done"}
```

## 🛠️ 技术架构

### 核心技术栈

- **FastAPI**: 现代、快速的Web框架
- **OpenAI API**: 大语言模型接口（通过SiliconFlow）
- **Pydantic**: 数据验证和序列化
- **Uvicorn**: ASGI服务器

### 项目结构

```
├── api_server.py      # 主服务器文件
├── index.html         # Web测试界面
├── requirements.txt   # 依赖包列表
└── README.md         # 项目文档
```

### 工具系统

项目采用模块化的工具系统设计：

```python
available_tools = {
    "get_current_weather": get_current_weather,
    "control_curtain": control_curtain,
    "control_air_conditioner": control_air_conditioner,
    "play_music": play_music,
    "control_lights": control_lights,
}
```

## 🔧 配置说明

### API配置

```python
aclient = AsyncOpenAI(
    api_key=os.environ.get("SILICONFLOW_API_KEY"),
    base_url="https://api.siliconflow.cn/v1"
)
```

### 模型配置

默认使用 `deepseek-ai/DeepSeek-V3.1` 模型，可在代码中修改：

```python
model="deepseek-ai/DeepSeek-V3.1"
```

## 📝 API文档

启动服务后，可访问以下地址查看详细的API文档：

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 🎯 使用示例

### 基本对话
```
用户: "你好"
助手: "您好！我是您的智能家居助手，可以帮您控制家中的各种设备。"
```

### 设备控制
```
用户: "把卧室的灯打开"
助手: "好的，我来为您打开卧室的灯。" [执行工具] "卧室的灯已经打开了。"
```

### 复合指令
```
用户: "我要睡觉了，帮我关闭所有灯光并且关闭窗帘"
助手: [依次执行多个工具调用] "好的，我已经为您关闭了所有房间的灯光并关闭了窗帘。"
```

## 🔍 故障排除

### 常见问题

1. **API密钥错误**
   - 检查环境变量 `SILICONFLOW_API_KEY` 是否正确设置
   - 确认API密钥有效且有足够的配额

2. **端口占用**
   - 修改 `api_server.py` 中的端口号：
   ```python
   uvicorn.run(app, host="0.0.0.0", port=8001)  # 改为其他端口
   ```

3. **依赖安装失败**
   - 使用虚拟环境：
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   venv\Scripts\activate     # Windows
   pip install -r requirements.txt
   ```

## 🚧 开发计划

- [ ] 添加更多智能家居设备支持
- [ ] 实现设备状态持久化
- [ ] 添加用户认证系统
- [ ] 支持语音输入输出
- [ ] 集成真实的IoT设备API

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🤝 贡献

欢迎提交 Issue 和 Pull Request 来改进这个项目！

## 📞 联系方式

如有问题或建议，请通过以下方式联系：

- 提交 GitHub Issue
- 发送邮件至 [your-email@example.com]

---

**注意**: 这是一个演示项目，工具调用返回的是模拟数据。在生产环境中使用时，请替换为真实的设备控制API。