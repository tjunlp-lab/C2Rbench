import google.generativeai as genai
import os
import json
import chardet
import pandas as pd
from PIL import Image
from pdf2image import convert_from_path
import fitz  # PyMuPDF
from pptx import Presentation
from docx import Document


def process_file(file_path):
    file_extension = file_path.split('.')[-1].lower()

    if file_extension in ['png', 'jpg', 'jpeg']:
        img = Image.open(file_path)
        return img
    elif file_extension == 'pdf':
        text = extract_text_from_pdf(file_path)  
        images = convert_from_path(file_path) 
        return text, images
    
    elif file_extension == 'pptx':
        prs = Presentation(file_path)
        images = []
        for slide in prs.slides:
            img = slide.shapes._spTree.getparent()
            images.append(img)
        return images

    elif file_extension == 'docx':
        doc = Document(file_path)
        text = "\n".join([para.text for para in doc.paragraphs])
        return text

    elif file_extension in ['csv', 'xlsx']:
        if file_extension == 'csv':
            with open(file_path, 'rb') as f:
                result = chardet.detect(f.read()) 
                encoding = result['encoding']
            df = pd.read_csv(file_path, encoding=encoding)
        elif file_extension == 'xlsx':
            excel_file = pd.ExcelFile(file_path)
            sheet_names = excel_file.sheet_names 
            df = {sheet: excel_file.parse(sheet) for sheet in sheet_names}
            df_string = ""
            for sheet, data in df.items():
                df_string += f"Sheet Name: {sheet}\n{data.to_string(index=False)}\n\n"
        
        return df_string

    else:
        raise ValueError(f"Unsupported file format: {file_extension}")



def extract_text_from_pdf(file_path):
    doc = fitz.open(file_path)
    text = ""
    for page_num in range(doc.page_count):
        page = doc.load_page(page_num)  
        text += page.get_text() 
    return text

def process_tasks(model, tasks_json):

    for id, task in enumerate(tasks_json):
        task_id = task.get("task_id")
        print(task_id)
        question = task.get("Question")
        file_names = task.get("File_name")
        if file_names: 
            files = [file.strip() for file in file_names.split("、")]  # 多个文件名用 "、" 分隔
        else:
            files = [] 

        reference_answer = task.get("Final answer")
        file_contents = []
        for file_name in files:
            file_path = f"data/files/{file_name}"
            file_contents.append(process_file(file_path))  
        combined_input = "\n".join([str(content) for content in file_contents])
        prompt = f"给你一个问题，请你首先给出思考过程，最后给出一个简短的结论（或者选项、答案）。请按照分析：{{你的分析}}\n\n答案：{{你的答案}}的格式来回复。\n\n"
        task_input = f"{prompt}问题：{question}\n文件：{combined_input}"
        print("task_input:", task_input)
        success = 0
        while success == 0:
            try:
                response = model.generate_content([task_input], stream=False)
                response.resolve()
                try:
                    tasks_json[id]["Response"] = response.text
                except Exception as e1:
                    tasks_json[id]["Response"] = '回答屏蔽'
                    print('Error!', e1, 'Retrying!')
                success = 1
            except Exception as e:
                error_message = e.message if hasattr(e, 'message') else str(e)
                if 'has no attribute' in error_message:
                    success = 1
                    print("请求失败：内容不安全或敏感")
                else:
                    print('Error!', e, 'Retrying!')

        with open('data/gemini_answer.json', 'w', encoding='utf-8') as f:
            json.dump(tasks_json, f, ensure_ascii=False, indent=2)


# Example usage
if __name__ == '__main__':
    apikey = "xxx"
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

    with open('data/testdata.json', 'r', encoding='utf-8') as f:
        tasks_json = json.load(f)
    updated_tasks = process_tasks(model, tasks_json)
    print("Processed tasks saved to data/gemini_answer.json")
