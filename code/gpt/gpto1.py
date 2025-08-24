import json
import pandas as pd
import base64
import openai
import os
from openai import OpenAI
from openai.types.chat.chat_completion import Choice

# 设置 OpenAI API 和 Kimi API
client = OpenAI(
api_key = "xxx",
base_url = "https://api.feidaapi.com/v1"
)


data = "data/data_web.json"
output_path = 'data/output/web_result/o1-mini_answer.json'
start_task_id = "07001"

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def ensure_output_file_exists(file_path):
    """确保输出文件存在，如果不存在则创建"""
    if not os.path.exists(file_path):
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump([], f, ensure_ascii=False)

def append_to_json_file(file_path, new_data):
    """追加数据到 JSON 文件"""
    ensure_output_file_exists(file_path)
    with open(file_path, 'r+', encoding='utf-8') as f:
        # 加载现有数据
        try:
            existing_data = json.load(f)
        except json.JSONDecodeError:
            existing_data = []
        # 添加新数据
        existing_data.extend(new_data)
        # 清空文件并重新写入
        f.seek(0)
        f.truncate()
        json.dump(existing_data, f, ensure_ascii=False, indent=2)

def search_impl(arguments):
    """调用 Kimi 的 $web_search 工具"""
    return arguments

def chat_with_kimi(messages):
    completion = client.chat.completions.create(
        model="o1-mini",
        messages=messages,
        temperature=0.0,
        tools=[
            {
                "type": "builtin_function",
                "function": {
                    "name": "$web_search",
                },
            }
        ]
    )
    return completion.choices[0]

def process_tasks(tasks_json, completed_tasks, start_task_id):
    for id, task in enumerate(tasks_json):
        task_id = task.get("task_id")
        if task_id < start_task_id:
            continue
        if any(t.get("task_id") == task_id for t in completed_tasks):
            print(f"Skipping already processed task {task_id}")
            continue

        print(f"Processing task {task_id}")
        question = task.get("Question")

        prompt = "给你一个问题，请结合联网搜索的结果，首先给出思考过程，最后给出一个简短的结论。请按照分析：{你的分析}\n\n答案：{你的答案}的格式来回复。\n\n"
        task_input = f"{prompt}问题：{question}\n"
        input_text = task_input
        print("input_text:", input_text)

        messages = [
            {"role": "system", "content": "你是一个结合联网搜索的问答模型。"},
            {"role": "user", "content": input_text},
        ]

        finish_reason = None
        while finish_reason is None or finish_reason == "tool_calls":
            choice = chat_with_kimi(messages)
            finish_reason = choice.finish_reason
            if finish_reason == "tool_calls":
                messages.append(choice.message)
                for tool_call in choice.message.tool_calls:
                    tool_call_name = tool_call.function.name
                    tool_call_arguments = json.loads(tool_call.function.arguments)
                    if tool_call_name == "$web_search":
                        tool_result = search_impl(tool_call_arguments)
                    else:
                        tool_result = f"Error: unable to find tool by name '{tool_call_name}'"

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "name": tool_call_name,
                        "content": json.dumps(tool_result),
                    })

        task_response = choice.message.content
        print("Response:", task_response)
        tasks_json[id]["Response"] = task_response
        completed_tasks.append(task)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(completed_tasks, f, ensure_ascii=False, indent=2)

ensure_output_file_exists(output_path)
with open(output_path, 'r', encoding='utf-8') as f:
    completed_tasks = json.load(f) if os.path.getsize(output_path) > 0 else []

with open(data, 'r', encoding='utf-8') as f:
    tasks_json = json.load(f)

process_tasks(tasks_json, completed_tasks, start_task_id)
print("o1-mini回答完毕")