# Unity Agent Server

面向 Unity 管线的可扩展 NPC Agent 服务端项目。

## 项目目标

该项目将大模型推理、NPC 模板、动作协议、会话记忆和 HTTP 接口拆分成独立模块，便于：

- 支持多 NPC 模板
- 支持多动作类型
- 对接 Unity 行为树、黑板和状态机
- 将自然语言推理留在服务端，将结构化动作消费留给 Unity

## 目录结构

```text
AgentServer/
├─ app/
│  ├─ api/routes/
│  │  ├─ agent.py
│  │  └─ health.py
│  ├─ actions/
│  │  └─ catalog.py
│  ├─ core/
│  │  ├─ config.py
│  │  └─ logging.py
│  ├─ graph/
│  │  ├─ builder.py
│  │  └─ nodes/agent_nodes.py
│  ├─ memory/
│  │  └─ session_store.py
│  ├─ models/
│  │  ├─ agent_state.py
│  │  └─ contracts.py
│  ├─ npc/
│  │  ├─ registry.py
│  │  ├─ template_models.py
│  │  └─ templates/goblin_guard.yaml
│  ├─ services/
│  │  ├─ action_mapper.py
│  │  ├─ agent_service.py
│  │  └─ prompt_service.py
│  └─ main.py
├─ .env.example
├─ config.yaml
└─ main.py
```

## 核心模块说明

- [`app/main.py`](app/main.py): FastAPI 应用入口，挂载路由、中间件和全局异常处理
- [`app/api/routes/agent.py`](app/api/routes/agent.py): Unity Agent 决策接口
- [`app/api/routes/health.py`](app/api/routes/health.py): 健康检查
- [`app/core/config.py`](app/core/config.py): 统一读取 YAML 与环境变量配置
- [`app/models/contracts.py`](app/models/contracts.py): Unity 请求与响应协议
- [`app/npc/registry.py`](app/npc/registry.py): NPC 模板注册与加载
- [`app/actions/catalog.py`](app/actions/catalog.py): 动作白名单与动作映射
- [`app/graph/builder.py`](app/graph/builder.py): LangGraph 构建器
- [`app/services/agent_service.py`](app/services/agent_service.py): Agent 编排服务

## 运行前准备

1. 复制 [` .env.example`](.env.example) 为 `.env`
2. 填写你的模型配置，至少包括：
   - `AGENT_LLM__API_KEY`
   - `AGENT_LLM__BASE_URL`
   - `AGENT_LLM__MODEL`
3. 安装依赖

示例依赖大致包括：

- `fastapi`
- `uvicorn`
- `pydantic`
- `pydantic-settings`
- `pyyaml`
- `langgraph`
- `langchain-openai`

## 启动方式

在 [`AgentServer`](.) 目录下运行：

```bash
python main.py
```

服务默认监听：

- `http://127.0.0.1:8000`

## 接口说明

### 健康检查

- `GET /health`

### Agent 决策接口

- `POST /agent/act`

请求体示例：

```json
{
  "request_id": "req-001",
  "session_id": "player-01-goblin-01",
  "npc_template_id": "goblin_guard",
  "player_input": "把路让开，不然我就动手了。",
  "environment": {
    "location": "camp_gate",
    "target_visible": true,
    "target_distance": 1.8,
    "self_hp_ratio": 0.9,
    "threat_level": "medium",
    "notes": ["player_is_armed"]
  },
  "blackboard": {
    "state_name": "Guard",
    "variables": {
      "patrolPoint": "gate_a"
    }
  },
  "allowed_actions": ["wait", "move_to_player", "attack", "run_away", "alert"],
  "debug": true
}
```

响应体示例：

```json
{
  "request_id": "req-001",
  "session_id": "player-01-goblin-01",
  "npc_template_id": "goblin_guard",
  "action": {
    "action_type": "attack",
    "target_type": "player",
    "target_id": null,
    "parameters": {
      "skill_slot": "basic_attack",
      "range": 2.0
    },
    "priority": 0,
    "can_interrupt": true
  },
  "dialogue": "再靠近一步，我就砍了你！",
  "emotion": "angry",
  "state_patch": {},
  "debug_info": {
    "npc_template_id": "goblin_guard",
    "system_prompt_excerpt": "...",
    "filtered_actions": [],
    "latency_ms": 120,
    "warnings": []
  },
  "error": null
}
```

## Unity 对接建议

Unity 不应直接解析大模型自然语言动作，而应只消费 [`ActionCommand`](app/models/contracts.py) 这样的结构化输出。

推荐映射方式：

- `action.action_type == "move"` -> 交给 NavMeshAgent
- `action.action_type == "attack"` -> 触发战斗系统或技能槽位
- `action.action_type == "trigger_state"` -> 推送到 Animator 或行为树状态切换
- `dialogue` -> NPC 头顶气泡、字幕或语音系统
- `emotion` -> 面部表情、语音风格、动画层控制
- `state_patch` -> 回写 Unity 黑板或状态机上下文

## NPC 模板扩展

你可以直接在 [`app/npc/templates/`](app/npc/templates) 下新增模板，例如：

- `merchant.yaml`
- `boss_guard.yaml`
- `villager.yaml`

每个模板建议定义：

- `template_id`
- `display_name`
- `persona`
- `system_rules`
- `allowed_actions`
- `default_emotion`
- `dialogue_style`
- `decision_policy`
- `extensions`

## 后续建议

下一步建议继续完善：

- 增加更多 NPC 模板
- 为 [`app/actions/catalog.py`](app/actions/catalog.py) 扩展更细的 Unity 动作协议
- 在 [`app/api/routes/agent.py`](app/api/routes/agent.py) 中补充 fallback 返回而不是直接 500
- 增加单元测试与集成测试
- 将记忆存储从内存切换到 Redis 或数据库
