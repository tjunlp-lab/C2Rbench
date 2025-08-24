import google.generativeai as genai
import PIL.Image
import numpy as np
import chardet
import pandas as pd
from docx import Document

def gemini(model, prompt, file_path1, file_path2):
    doc1 = extract_text_from_docx(file_path1)
    doc2 = extract_text_from_docx(file_path2)
    text = doc1 + doc2
    print (text)

    # Pass the text and the string version of the CSV to the model
    response = model.generate_content([prompt, text], stream=False)
    response.resolve()
    # Print the model's response
    print(response.text)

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

if __name__ == '__main__':
    prompt="给你一个问题，请你首先给出思考过程，最后给出一个简短的结论（或者选项、答案）。请按照分析：{你的分析}\n\n答案：{你的答案}的格式来回复。“我”为什么认为赵贵翁、小孩子和其他人都对“我”充满敌意？"
    file_path1='data/files/06027a.docx'
    file_path2='data/files/06027b.docx'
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
    gemini(model,prompt,file_path1,file_path2)