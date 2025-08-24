import google.generativeai as genai
def delete_files():
    apikey = "xxx"
    genai.configure(api_key=apikey)
    print("My files:")
    for f in genai.list_files():
        print("  ", f.name)
        f.delete()
if __name__ == "__main__":
    delete_files()
    