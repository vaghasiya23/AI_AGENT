from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

# Pick a model (change if needed)
model_id = "HuggingFaceH4/zephyr-7b-beta"

# Load tokenizer & model
tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=torch.float16, device_map="auto")

# Your prompt
prompt = """Generate 5 exam-style questions from the topic: Computer Networks.

- Each question must be at least one full sentence.
- Each should be a different type: Multiple Choice, Short Answer, True/False, Matching.
- Format them clearly as a numbered list.
- Provide the correct answer after each question.
- Each answer should be at least 2 sentences long."""

# Tokenize input
inputs = tokenizer(prompt, return_tensors="pt").to("cuda")

# Generate
outputs = model.generate(
    **inputs,
    max_new_tokens=1000,
    do_sample=True,
    temperature=0.7,
    top_p=0.9
)

# Decode & print
print(tokenizer.decode(outputs[0], skip_special_tokens=True))
print(tokenizer.decode(outputs[0], skip_special_tokens=True))
print(tokenizer.decode(outputs[0], skip_special_tokens=True))