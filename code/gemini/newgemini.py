import google.generativeai as genai
import os
import json
import chardet
import pandas as pd
from PIL import Image
import PyPDF2
from pptx import Presentation
from docx import Document
import time
from http.client import RemoteDisconnected
from googleapiclient.errors import HttpError
from delete_files import delete_files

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

def retry_upload(file_path, retries=5, delay=5):
    for attempt in range(retries):
        try:
            sample_pdf = genai.upload_file(file_path)
            print(f"文件 {file_path} 上传成功!")
            return sample_pdf  
        except (RemoteDisconnected, HttpError) as e:
            print(f"尝试上传文件失败，第 {attempt + 1} 次: {e}")
            if attempt < retries - 1:
                time.sleep(delay)
                delay *= 2  
            else:
                print("多次重试失败，无法上传文件。")
                return extract_text_from_file(file_path)

def gemini_file_upload(file_path, model, prompt):
    file_extension = file_path.split('.')[-1].lower()

    if file_extension == 'pdf' or file_extension == 'csv':
        return retry_upload(file_path)
    elif file_extension == 'xlsx':
        df = pd.read_excel(file_path)
        csv_path = file_path.replace('.xlsx', '.csv')
        df.to_csv(csv_path, index=False)
        return retry_upload(csv_path)
    elif file_extension in ['png', 'jpg', 'jpeg']:
        img = Image.open(file_path)
        return img
    else:
        file_content = extract_text_from_file(file_path)
        print("file_content:",file_content)
        return file_content

def extract_text_from_file(file_path):
    file_extension = file_path.split('.')[-1].lower()
    print("file_path:",file_path)
    if file_extension == 'pdf':
        return extract_text_from_pdf(file_path)
    elif file_extension in ['docx','doc']:
        return extract_text_from_docx(file_path)
    elif file_extension == 'pptx':
        return extract_text_from_pptx(file_path)
    elif file_extension == 'csv':
        return pd.read_csv(file_path).to_string()
    elif file_extension == 'xlsx':
        df = pd.read_excel(file_path)
        return df.to_string()
    else:
        raise ValueError(f"Unsupported file format: {file_extension}")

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

def process_tasks(model, tasks_json):
    for id, task in enumerate(tasks_json):
        task_id = task.get("task_id")
        print(task_id)
        question = task.get("Question")
        file_names = task.get("File_name")
        files = [file.strip() for file in file_names.split("、")] if file_names else []
        reference_answer = task.get("Final answer")

        prompt = f"给你一个问题，请你首先给出思考过程，最后给出一个简短的结论（或者选项、答案）。请按照分析：{{你的分析}}\n\n答案：{{你的答案}}的格式来回复。"

        file_contents = []
        for file_name in files:
            file_path = f"data/files/{file_name}"
            file_content = gemini_file_upload(file_path, model, prompt)
            file_contents.append(file_content)
        print("file_contents:",file_contents)

        if len(file_contents) == 0:
            task_input = f"{prompt}问题：{question}"
        else:
            task_input = f"{prompt}问题：{question}\n文件："
        input_list = [task_input]

        for file_content in file_contents:
            input_list.append(file_content)
        print("input_list:",input_list)
        
        success = 0
        while success == 0:
            try:
                response = model.generate_content(input_list, stream=False)
                response.resolve()
                tasks_json[id]["Response"] = response.text
                success = 1
            except Exception as e:
                print('Error!', e, 'Retrying!')
                error_message = str(e)
                if 'has no attribute' in error_message:
                    success = 1
                    print("请求失败：内容不安全或敏感")
                else:
                    print('Error!', e, 'Retrying!')
        delete_files()
        with open('data/gemini_answer.json', 'w', encoding='utf-8') as f:
            json.dump(tasks_json, f, ensure_ascii=False, indent=2)

if __name__ == '__main__':
    apikey = "xxx"  # 替换为您的API密钥
    genai.configure(api_key=apikey)
    model_name = "gemini-1.5-flash"
    generation_config = {
        "temperature": 0.0,
    }
    safety_settings = [
        {
            "category": "HARM_CATEGORY_HARASSMENT",
            "threshold": "BLOCK_NONE"
        },
        {
            "category": "HARM_CATEGORY_HATE_SPEECH",
            "threshold": "BLOCK_NONE"
        },
        {
            "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
            "threshold": "BLOCK_NONE"
        },
        {
            "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
            "threshold": "BLOCK_NONE"
        },
    ]
    model = genai.GenerativeModel(model_name=model_name, 
                                  generation_config=generation_config,
                                  safety_settings=safety_settings)

    with open('data/data.json', 'r', encoding='utf-8') as f:
        tasks_json = json.load(f)
    updated_tasks = process_tasks(model, tasks_json)
    print("Processed tasks saved to data/gemini_answer.json")
