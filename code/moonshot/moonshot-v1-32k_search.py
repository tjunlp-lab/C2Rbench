import json
import pandas as pd
import base64
import openai
import os
import time
from typing import *
 
import os
import json
 
from openai import OpenAI
from openai.types.chat.chat_completion import Choice
 
client = OpenAI(
    base_url="https://api.moonshot.cn/v1",
    api_key="xxx"
)


data = "data/data_web.json"
output_path = 'data/output/web_result/moonshot-v1-32k_search_answer.json'
start_task_id = "07001"
# search 工具的具体实现，这里我们只需要返回参数即可
def search_impl(arguments: Dict[str, Any]) -> Any:
    """
    在使用 Moonshot AI 提供的 search 工具的场合，只需要原封不动返回 arguments 即可，
    不需要额外的处理逻辑。
 
    但如果你想使用其他模型，并保留联网搜索的功能，那你只需要修改这里的实现（例如调用搜索
    和获取网页内容等），函数签名不变，依然是 work 的。
 
    这最大程度保证了兼容性，允许你在不同的模型间切换，并且不需要对代码有破坏性的修改。
    """
    return arguments
 
 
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

def chat(messages) -> Choice:
    completion = client.chat.completions.create(
        model="moonshot-v1-32k",
        messages=messages,
        temperature=0.0,
        tools=[
            {
                "type": "builtin_function",  # <-- 使用 builtin_function 声明 $web_search 函数，请在每次请求都完整地带上 tools 声明
                "function": {
                    "name": "$web_search",
                },
            }
        ]
    )
    return completion.choices[0]

    
def main(tasks_json, completed_tasks,start_task_id):
    for id, task in enumerate(tasks_json):
        task_id = task.get("task_id")
        if task_id < start_task_id:
            continue
        if any(t.get("task_id") == task_id for t in completed_tasks):
            print(f"Skipping already processed task {task_id}")
            continue

        print(f"Processing task {task_id}")
        question = task.get("Question")
        
        prompt = "给你一个问题，请你首先给出思考过程，最后给出一个简短的结论（或者选项、答案）。请按照分析：{你的分析}\n\n答案：{你的答案}的格式来回复。\n\n"
        task_input = f"{prompt}问题：{question}\n"
        input_text = task_input
        print("input_text:",input_text)
        messages = [{"role": "user", "content": input_text}]
        success = 0
        max_retries = 10000
        retry_counter = 0
        while success == 0:
            try:
                finish_reason = None
                while finish_reason is None or finish_reason == "tool_calls":
                    choice = chat(messages)
                    finish_reason = choice.finish_reason
                    if finish_reason == "tool_calls":  # <-- 判断当前返回内容是否包含 tool_calls
                        messages.append(choice.message)  # <-- 我们将 Kimi 大模型返回给我们的 assistant 消息也添加到上下文中，以便于下次请求时 Kimi 大模型能理解我们的诉求
                        for tool_call in choice.message.tool_calls:  # <-- tool_calls 可能是多个，因此我们使用循环逐个执行
                            tool_call_name = tool_call.function.name
                            tool_call_arguments = json.loads(tool_call.function.arguments)  # <-- arguments 是序列化后的 JSON Object，我们需要使用 json.loads 反序列化一下
                            if tool_call_name == "$web_search":
                                tool_result = search_impl(tool_call_arguments)
                            else:
                                tool_result = f"Error: unable to find tool by name '{tool_call_name}'"
            
                            # 使用函数执行结果构造一个 role=tool 的 message，以此来向模型展示工具调用的结果；
                            # 注意，我们需要在 message 中提供 tool_call_id 和 name 字段，以便 Kimi 大模型
                            # 能正确匹配到对应的 tool_call。
                            messages.append({
                                "role": "tool",
                                "tool_call_id": tool_call.id,
                                "name": tool_call_name,
                                "content": json.dumps(tool_result),  # <-- 我们约定使用字符串格式向 Kimi 大模型提交工具调用结果，因此在这里使用 json.dumps 将执行结果序列化成字符串
                            })
            
                print(choice.message.content)
                print(f"Raw response: {choice.message.content}")  # Debugging

                # Extract response text
                tasks_json[id]["Response"] = choice.message.content
                success = 1
                time.sleep(5)

            except Exception as e:
                time.sleep(5)
                print(f"Error processing task {id}: {e}")
                retry_counter += 1
                if retry_counter >= max_retries:
                    print(f"Max retries reached for task {id}. Skipping.")
                    tasks_json[id]["Response"] = "Max retries reached. Task skipped."
                    time.sleep(5)
                    break
                
            
        print(tasks_json[id]["Response"])
        completed_tasks.append(task)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(completed_tasks, f, ensure_ascii=False, indent=2)


ensure_output_file_exists(output_path)
with open(output_path, 'r', encoding='utf-8') as f:
    completed_tasks = json.load(f) if os.path.getsize(output_path) > 0 else []

with open(data, 'r', encoding='utf-8') as f:
    tasks_json = json.load(f)
if __name__ == '__main__':
    main(tasks_json, completed_tasks, start_task_id)
    print("moonshot-v1-32k回答完毕")