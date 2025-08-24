import json
import os
from docx import Document
import PyPDF2
from pptx import Presentation
import chardet
import pandas as pd
import time
import dashscope
data = "data/data.json"
output_path = 'data/output/result/qwen/qvq-72b-preview_answer.json'
start_task_id = "01072"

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

def extract_text_from_pptx(file_path):
    try:
        prs = Presentation(file_path)
        text = ''
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text += shape.text + '\n'
        return text
    except Exception as e:
        print(f"Error extracting text from PPTX {file_path}: {e}")
        return None

def extract_text_from_pdf(file_path):
    try:
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            text = ''
            for page in reader.pages:
                text += page.extract_text()
        return text
    except Exception as e:
        print(f"Error extracting text from PDF {file_path}: {e}")
        return None
def extract_text_from_docx(file_path):
    # 打开文档
    doc = Document(file_path)
    all_text = []

    # 提取段落文本
    for paragraph in doc.paragraphs:
        if paragraph.text.strip():  # 仅添加非空段落
            all_text.append(paragraph.text)

    # 提取表格中的文本
    for table in doc.tables:
        for row in table.rows:
            row_text = []
            for cell in row.cells:
                row_text.append(cell.text.strip())  # 提取单元格文本
            all_text.append(" | ".join(row_text))  # 将一行的单元格文本用分隔符连接

    return "\n".join(all_text) 

def process_file(file_path):
    file_extension = file_path.split('.')[-1].lower()
    if file_extension == 'pdf':
        text = extract_text_from_pdf(file_path)  
        return text
    
    elif file_extension == 'pptx':
        text = extract_text_from_pptx(file_path)
        return  text

    elif file_extension == 'docx':
        text = extract_text_from_docx(file_path)
        return text
    
    elif file_extension in ['csv', 'xlsx']:
        df_string = ""
        if file_extension == 'csv':
            # 检测编码并读取 CSV 文件
            with open(file_path, 'rb') as f:
                result = chardet.detect(f.read())
                encoding = result['encoding']
            df = pd.read_csv(file_path, encoding=encoding)

        elif file_extension == 'xlsx':
            # 读取 Excel 文件时保留sheet信息
            xl = pd.ExcelFile(file_path)
            sheet_data = {}  # To store data of each sheet
            
            for sheet_name in xl.sheet_names:
                df = xl.parse(sheet_name)
                sheet_content = ""
                for index, row in df.iterrows():
                    row_text = " | ".join([str(cell) for cell in row.values])
                    sheet_content += row_text + "\n"
                sheet_data[sheet_name] = sheet_content.strip()
            
            # Optionally, you can return the sheet names and their corresponding contents
            return sheet_data
        
        return df_string.strip()
    else:
        raise ValueError(f"Unsupported file format: {file_extension}")

    
def process_tasks(tasks_json, completed_tasks,start_task_id):
    for id, task in enumerate(tasks_json):
        task_id = task.get("task_id")
        if task_id < start_task_id:
            continue
        if any(t.get("task_id") == task_id for t in completed_tasks):
            print(f"Skipping already processed task {task_id}")
            continue

        print(f"Processing task {task_id}")
        question = task.get("Question")
        file_names = task.get("File_name")
        if file_names: 
            files = [file.strip() for file in file_names.split("、")]  # 多个文件名用 "、" 分隔
        else:
            files = [] 
        # 过滤图片文件
        image_paths = []
        for file_name in files:
            file_path = f"data/files/{file_name}"
            if os.path.isfile(file_path) and file_path.lower().endswith(('jpg', 'jpeg', 'png', 'gif', 'bmp')):
                print(f"Found image: {file_path}")
                image_paths.append(file_path)
        
        prompt = "给你一个问题，请你首先给出思考过程，最后给出一个简短的结论（或者选项、答案）。请按照分析：{你的分析}\n\n答案：{你的答案}的格式来回复。\n\n"
        task_input = f"{prompt}问题：{question}\n"
        
        if image_paths:
            messages = [{"role": "user", "content": []}]
            for image_path in image_paths:
                messages[0]["content"].append({"image": image_path})
            # 添加文本内容
            messages[0]["content"].append({"text": task_input})
                
        else:
            file_contents = []
            for file_name in files:
                file_path = f"data/files/{file_name}"
                file_contents.append(process_file(file_path))  
            combined_input = "\n".join([str(content) for content in file_contents])
            if file_contents == [] :
                task_input = f"{prompt}问题：{question}"  
            else :
                task_input = f"{prompt}问题：{question}\n\n文件内容：{combined_input}"
            input_text = task_input
            print("input_text:",input_text)
            messages = [{"role": "user", "content": [{"text": input_text}]}]
        success = 0
        retry_counter = 0
        max_retries = 100

        while success == 0:
            try:
                # Check input length
                if not (1 <= len(messages) <= 30000):
                    print(f"Error: Input length {len(messages)} is out of range [1, 30000].")
                    tasks_json[id]["Response"] = "文件过大"
                    success = 1
                    continue

                # API call
                response = dashscope.MultiModalConversation.call(
                    api_key="xxx",
                    model="qvq-72b-preview",
                    messages=messages,
                    temperature = 0
                )
                print(f"Raw response: {response}")  # Debugging

                # Check for API errors
                if response.get("status_code", 200) != 200:
                    print(f"API Error: {response.get('message', 'Unknown error')}")
                    tasks_json[id]["Response"] = f"API error: {response.get('message', 'Unknown error')}"
                    success = 1
                    continue

                # Parse response output
                output = response.get("output")
                if output is None:
                    print(f"No output in response for task {id}.")
                    tasks_json[id]["Response"] = "No valid output returned."
                    success = 1
                    continue

                # Extract content
                choices = output.get("choices", [])
                if not choices:
                    print(f"No choices in output for task {id}.")
                    tasks_json[id]["Response"] = "No choices found."
                    success = 1
                    continue

                # Extract response text
                message_content = choices[0].get("message", {}).get("content", [{}])
                response_text = message_content[0].get("text", "No response text.")
                tasks_json[id]["Response"] = response_text
                success = 1

            except Exception as e:
                print(f"Error processing task {id}: {e}")
                retry_counter += 1
                if retry_counter >= max_retries:
                    print(f"Max retries reached for task {id}. Skipping.")
                    tasks_json[id]["Response"] = "Max retries reached. Task skipped."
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

process_tasks(tasks_json, completed_tasks, start_task_id)
print("qwen回答完毕")