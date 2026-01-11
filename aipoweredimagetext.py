from config import HF_API_KEY
import requests
from PIL import Image
import io
import os
import json

def query_hf_api(api_url,payload=None,files=None,method="post"):
    headers={"Authorization":f"Bearer {HF_API_KEY}"}
    try:
        if method.lower()=="post":
            response=requests.post(api_url,headers=headers,json=payload,files=files)
        else:
            response=requests.post(api_url,headers=headers,params=payload)
        
        if response.status_code!=200:
            raise Exception (f"status {response.status_code} : {response.text}")
        return response.content
    except Exception as e:
        print("Error in API", e)
        raise

def get_basic_caption(image,model="nlpconnect/vit-gpt2-image-captioning"):
    print("Generating basic captiion using nlpconnect/vit-gpt2-image-captioning")
    api_url=f"https://api-inference.huggingface.co/models/{model}"
    buffered=io.BytesIO()
    image.save(buffered,format="JPG")
    buffered.seek(0)
    headers={"Authorization":f"Bearer {HF_API_KEY}"}
    response=requests.post(api_url,headers=headers,data=buffered.read())
    result=response.json()

    if isinstance(result,dict) and "error" in result:
        return f"Error {result['error']}"
    
    caption=result[0].get("generated_text","no captiohn found")
    return caption

def generate_text(prompt,model="gpt2",max_new_tokens=60):
    print("generating text with prmpt :", prompt)
    api_url=f"https://api-inference.huggingface.co/models/{model}"
    payload={"inputs":prompt,"parameters":{"max_new_tokens":max_new_tokens}}
    text_bytes=query_hf_api(api_url,payload=payload)
    try:
        result=json.loads(text_bytes.decode("utf-8"))
    except Exception as e:
        raise Exception("Failed to decode text generation")
    
    if isinstance(result,dict) and "error" in result:
        raise Exception(result["error"])
    generated=result[0].get("generated_text","no text found")
    return generated

def truncated_text(text,word_limit):
    words=text.strip().split()
    return " ".join(words[:word_limit])

def print_menu():
    print("=====Image to text conversion=====")
    print(f"""
    select output type:
    1. caption(5 words)
    2.Description(30 words)
    3.Summary(50 words)
    4. Exit      
    """)

def main():
    image_path=input("Enter the image for text generation")
    if not os.path.exists(image_path):
        print(f"the file {image_path} doesnt exist")
        return
    try:
        image=Image.open(image_path)
    except Exception as e:
        print("failed to open the image",e)
        return
    
    basic_caption=get_basic_caption(image)
    print(f"basic caption : {basic_caption}")

    while True:
        print_menu()
        choice=int(input("enter your choice"))

        if choice==1:
            caption=truncated_text(basic_caption,5)
            print(f"Caption (5 words) : {caption}")
        elif choice==2:
            prompt=f"Expand the following caption into detailed description in exactly 30 words:{basic_caption}"
            try:
                generated=generate_text(prompt,max_new_tokens=40)
                description=truncated_text(generated,30)
                print("Description (30 words):",description)
            except Exception as e:
                print("failed tp generate description")
        elif choice==3:
            prompt=f"Summarize the content of the image deescribed by this caption into summary of exactly 50 words: {basic_caption}"
            try:
                generated=generate_text(prompt,max_new_tokens=60)
                summary=truncated_text(generated,50)
                print("summary (50 words):", summary)
            except Exception as e:
                print("failed to generate summary")
        elif choice==4:
            print("Goodbye")
            break
        else:
            print("Invalid input enter 1-4 choice only")

if __name__=="__main__":
    main()