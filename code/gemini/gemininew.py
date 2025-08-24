import google.generativeai as genai
import os
import json
import time
import pandas as pd
from PIL import Image
from pptx import Presentation
from docx import Document
from googleapiclient.errors import HttpError
from http.client import RemoteDisconnected
from google.cloud import aiplatform
import PyPDF2

MAX_FILE_SIZE_MB = 7
MAX_TOTAL_SIZE_MB = 20

def convert_xlsx_to_csv(xlsx_file):
    try:
        df = pd.read_excel(xlsx_file)
        csv_file_path = xlsx_file.replace('.xlsx', '.csv')
        df.to_csv(csv_file_path, index=False)
        print(f"Successfully converted {xlsx_file} to CSV: {csv_file_path}")
        return csv_file_path
    except Exception as e:
        print(f"Failed to convert XLSX file: {e}")
        raise

def is_file_too_large(file_path):
    file_size = os.path.getsize(file_path) / (1024 * 1024)  
    return file_size > MAX_FILE_SIZE_MB

def is_total_size_too_large(file_paths):
    total_size = sum(os.path.getsize(file_path) for file_path in file_paths) / (1024 * 1024)  # Total size in MB
    return total_size > MAX_TOTAL_SIZE_MB

def extract_text_from_large_file(file_path):
    file_extension = file_path.split('.')[-1].lower()
    if file_extension == 'pdf':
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
    elif file_extension == 'docx':
        try:
            doc = Document(file_path)
            text = "\n".join([para.text for para in doc.paragraphs])
            return text
        except Exception as e:
            print(f"Error extracting text from DOCX {file_path}: {e}")
            return None
    elif file_extension == 'pptx':
        try:
            prs = Presentation(file_path)
            slides_text = []
            for slide in prs.slides:
                slide_text = "\n".join([shape.text for shape in slide.shapes if hasattr(shape, "text")])
                slides_text.append(slide_text)
            return "\n".join(slides_text)
        except Exception as e:
            print(f"Error extracting text from PPTX {file_path}: {e}")
            return None
    elif file_extension == 'csv':
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()  # Return the raw CSV text
        except Exception as e:
            print(f"Error reading CSV {file_path}: {e}")
            return None
    elif file_extension == 'xlsx':
        csv_file = convert_xlsx_to_csv(file_path)
        return extract_text_from_large_file(csv_file)  # Return content of converted CSV

    else:
        print(f"Unsupported file type for text extraction: {file_path}")
        return None


def retry_upload(file_path, retries=3, delay=1):
    if is_file_too_large(file_path):
        print(f"文件 {file_path} 大小超过7MB，跳过上传。")
        file_text = extract_text_from_large_file(file_path)
        return file_text  # Return None if the file is too large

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
                raise  

def test_gemini_file_upload(apikey, prompt, file_paths):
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
    
    uploaded_files = []
    for file_path in file_paths:
        file_extension = file_path.split('.')[-1].lower()

        if file_extension in ['csv', 'pdf']:
            uploaded_files.append(retry_upload(file_path))  
        elif file_extension in ['png', 'jpg', 'jpeg']:
            img = Image.open(file_path)
            uploaded_files.append(img)
        else:
            print(f"Skipping unsupported file type: {file_path}")

    if uploaded_files: 
        response = model.generate_content([prompt] + uploaded_files, stream=False)
        response.resolve()
        return response.text
    else:
        print("No valid files to upload.")
        return None


def process_file(file_path):
    file_extension = file_path.split('.')[-1].lower()
    
    if file_extension in ['png', 'jpg', 'jpeg']:
        img = Image.open(file_path)
        return img  
    
    elif file_extension == 'pdf' or file_extension == 'csv':
        return file_path  # We return the path to upload it later
    
    elif file_extension == 'docx':
        doc = Document(file_path)
        text = "\n".join([para.text for para in doc.paragraphs])
        return text
    
    elif file_extension == 'pptx':
        prs = Presentation(file_path)
        slides_text = []
        for slide in prs.slides:
            slide_text = "\n".join([shape.text for shape in slide.shapes if hasattr(shape, "text")])
            slides_text.append(slide_text)
        return "\n".join(slides_text)
    
    elif file_extension == 'xlsx':
        csv_file = convert_xlsx_to_csv(file_path)
        return csv_file  
    
    else:
        raise ValueError(f"Unsupported file format: {file_extension}")


def process_tasks(apikey, tasks_json):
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
    
    for task in tasks_json:
        task_id = task.get("task_id")
        question = task.get("Question")
        file_names = task.get("File_name")
        
        if file_names:
            files = [file.strip() for file in file_names.split("、")]
            file_paths = [f"data/files/{file}" for file in files]
            
            if is_total_size_too_large(file_paths):
                task["Response"] = "文件过大"
                continue  

            file_contents = []
            updated_file_paths = [] 

            for file_path in file_paths:
                file_content = process_file(file_path)
                if file_path.endswith('.xlsx'):
                    file_content = convert_xlsx_to_csv(file_path)
                updated_file_paths.append(file_content) 

            if any(file_path and is_file_too_large(file_path) for file_path in updated_file_paths):
                task["Response"] = "文件过大"
            else:
                prompt = f"给你一个问题，请你首先给出思考过程，最后给出一个简短的结论（或者选项、答案）。请按照分析：{{你的分析}}\n\n答案：{{你的答案}}的格式来回复。\n\n{question}"
                response_text = test_gemini_file_upload(apikey, prompt, updated_file_paths)
                task["Response"] = response_text
        else:
            prompt = f"给你一个问题，请你首先给出思考过程，最后给出一个简短的结论（或者选项、答案）。请按照分析：{{你的分析}}\n\n答案：{{你的答案}}的格式来回复。\n\n{question}"
            response_text = genai.GenerativeModel(model_name=model_name, 
                                 generation_config=generation_config,
                                 safety_settings=safety_settings).generate_content([prompt], stream=False).resolve().text
            task["Response"] = response_text
        print(response_text)
        with open('data/gemini_testanswer.json', 'w', encoding='utf-8') as f:
            json.dump(tasks_json, f, ensure_ascii=False, indent=4)

if __name__ == '__main__':
    apikey = "xxx"
    with open('data/testdata.json', 'r', encoding='utf-8') as f:
        tasks_json = json.load(f)
    process_tasks(apikey, tasks_json)
    print("任务处理完成，响应已保存至 data/gemini_testanswer.json")
