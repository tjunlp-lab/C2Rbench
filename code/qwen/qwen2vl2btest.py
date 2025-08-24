import os
import torch

os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
os.environ["CUDA_VISIBLE_DEVICES"]="2,3"

from transformers import Qwen2VLForConditionalGeneration, AutoProcessor,AutoTokenizer

model_dir = "/data/wjr/LLM-Research/Qwen2-VL-2B-Instruct"

processor = AutoProcessor.from_pretrained(model_dir)
model = Qwen2VLForConditionalGeneration.from_pretrained(
    model_dir, torch_dtype=torch.float16, device_map="auto"
)
from qwen_vl_utils import process_vision_info
prompt = "给你一个问题，请你首先给出思考过程，最后给出一个简短的结论（或者选项、答案）。请按照分析：{你的分析}\n\n答案：{你的答案}的格式来回复。\n\n"
question = "从所给的四个选项中，选择最合适的一个填入问号处，使之呈现一定规律性。"
task_input = f"{prompt}问题：{question}\n"
image = "benchmark/data/files/01001.png"
messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "image",  # Add the 'type' field here to specify it's an image
                "image": "benchmark/data/files/01102.png"
            },
            {
                "type": "image",  # Add the 'type' field here to specify it's an image
                "image": "benchmark/data/files/01103.png"
            },
            {
                "type": "text",  # Specify the 'type' of this part of the message
                "text": "给你一个问题，请你首先给出思考过程，最后给出一个简短的结论（或者选项、答案）。请按照分析：{你的分析}\n\n答案：{你的答案}的格式来回复。\n\n问题：左边给定的是纸盒的外表面，下面哪一项能由它折叠而成？"
            }
        ]
    }
]

# Preparation for inference
text = processor.apply_chat_template(
    messages, tokenize=False, add_generation_prompt=True
)
image_inputs, video_inputs = process_vision_info(messages)
inputs = processor(
    text=[text],
    images=image_inputs,
    videos=video_inputs,
    padding=True,
    return_tensors="pt",
)
inputs = inputs.to("cuda")


# Inference: Generation of the output
generated_ids = model.generate(**inputs, max_new_tokens=128)
generated_ids_trimmed = [
    out_ids[len(in_ids) :] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
]
output_text = processor.batch_decode(
    generated_ids_trimmed, skip_special_tokens=True, clean_up_tokenization_spaces=False
)
print(output_text)
