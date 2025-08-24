from zhipuai import ZhipuAI
from pathlib import Path
import json
import pandas as pd
import time

# 填写自己的APIKey
client = ZhipuAI(api_key="xxx")

#读取 JSON 数据
with open('data/testdata.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# 创建一个空的列表来存储结果
results = []

# 定义提取文本内容的函数
def extract_text_content(file_path):
    file_01 = client.files.create(file=file_path, purpose="file-extract")
    content = json.loads(client.files.content(file_01.id).content)["content"]
    return file_01.id, content  # 返回文件ID和内容

# 获取总任务数
total_tasks = len(data)
start_time = time.time()  # 记录开始时间

# 从特定的 Task ID 开始处理
start_task_id = "01001"
start_index = next((i for i, task in enumerate(data) if task['task_id'] == start_task_id), 0)

# 遍历每个任务，提取 Question 和 File_name
for index in range(start_index, total_tasks):
    task = data[index]
    question = task['Question']
    
    # 打印当前进度
    elapsed_time = time.time() - start_time
    estimated_total_time = (elapsed_time / (index + 1)) * total_tasks
    remaining_time = estimated_total_time - elapsed_time

    print(f"Processing Task {index + 1} of {total_tasks}... Estimated remaining time: {remaining_time:.2f} seconds")

    # 获取文件名列表
    file_names = task.get('File_name', None)

    if isinstance(file_names, str) and file_names != "":
        # 处理中文逗号和中文句号，将其替换为英文逗号，确保文件名正确解析
        file_names = [fn.strip() for fn in file_names.replace('、', ',').replace('。', ',').split(',')]

    # 生成文件路径列表
    file_paths = [Path("data/files") / fn for fn in file_names]

    # 处理每个文件
    file_ids = []  # 存储上传文件的ID
    file_content = ""  # 用于存储文件内容
    files_exist = True  # 检查文件是否存在的标志

    for file_path in file_paths:
        if file_path.exists():  # 确保文件存在
            if file_path.stat().st_size > 50 * 1024 * 1024:  # 文件大小超过 50MB，跳过处理
                print(f"文件太大，跳过处理: {file_path}")
                file_content = ""  # 模型输出为空
                continue
            # 提取文件内容
            file_id, content = extract_text_content(file_path)
            file_ids.append(file_id)
            file_content += content + "\n"  # 将每个文件的内容追加到 file_content
        else:
            print(f"文件不存在: {file_path}")
            files_exist = False  # 标记至少有一个文件不存在

    # 生成请求消息
    if files_exist:
        message_content = (
            "给你一个问题，请你首先给出思考过程，最后给出一个简短的结论（或者选项、答案）。请按照分析：{你的分析}\n\n答案：{你的答案}的格式来回复。"
            f"问题：{question}\n\n"
            f"相关文件内容：{file_content}\n\n"
        )
    else:
        message_content = (
            "给你一个问题，请你首先给出思考过程，最后给出一个简短的结论（或者选项、答案）。请按照分析：{你的分析}\n\n答案：{你的答案}的格式来回复。"
            f"问题：{question}\n\n"
        )

    print(message_content)

    # 发送请求到模型
    success = 0
    while success == 0:
        try:
            response = client.chat.completions.create(
                model="glm-4-flash",
                messages=[
                    {"role": "user", "content": message_content}
                ],
                temperature=0.0,
                do_sample = False
            )
            success = 1
            model_response = response.choices[0].message.content
        except Exception as e:
            error_message = e.message if hasattr(e, 'message') else str(e)
            if '不安全或敏感' in error_message:
                success = 1
                model_response = '敏感屏蔽'
                print("请求失败：内容不安全或敏感")
            else:   
                print('Error!', e, 'Retrying!')
            

    # 打印模型的响应
    print(f"Task ID: {task['task_id']}")
    print(model_response)
    print("-" * 40)

    # 将任务 ID 和模型响应添加到结果列表中，保留所有字段
    results.append({**task, "Response": model_response})
    # 保存到文件
    with open('data/output/result/glm4/glm4flash_testanswer.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=4)
        

    # 删除文件
    from test_glm4_delete import delete_files  # 确保该文件中有定义该函数
    delete_files()

print("data/output/result/glm4/glm4flash_testanswer.json")
