from zhipuai import ZhipuAI

# 初始化 ZhipuAI 客户端
client = ZhipuAI(api_key="")  # 请填写您自己的APIKey

def delete_files():
    # 请求文件列表
    result = client.files.list(
        purpose="file-extract"  # 支持 batch、file-extract、fine-tune
    )
    
    print(result)  # 输出响应以调试

    # 检查返回结果是否包含文件
    if hasattr(result, 'data') and isinstance(result.data, list):
        file_objects = result.data
        
        # 遍历文件列表，逐个删除文件
        for file_object in file_objects:
            file_id = file_object.id  # 访问 id 属性
            print(f"Deleting file ID: {file_id}")
            delete_result = client.files.delete(file_id=file_id)
            print(f"Delete result for {file_id}: {delete_result}")
    else:
        print("No files found to delete or response format is incorrect.")

if __name__ == "__main__":
    delete_files()

