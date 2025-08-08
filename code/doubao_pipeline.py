from openai import OpenAI
import io
import csv
import os


def json_to_csv_string(data):
    if not data:
        return ""

    # Use all keys from the first item
    fieldnames = list(data[0].keys())

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(data)

    return output.getvalue()

# 加载 prompt 模板并替换变量
def load_prompt(template_path, input_data, blocked_columns):
    filtered_data = [
        {k: v for k, v in entry.items() if k not in blocked_columns}
        for entry in input_data
    ]

    with open(template_path, "r", encoding="utf-8") as f:
        template = f.read()

    template = template.replace("{{input}}", json_to_csv_string(filtered_data))
    template = template.replace("{{num}}", str(len(input_data)))
    return template


# 豆包模型接口封装类
class DouBao:
    def __init__(self, doubao_api_key, model):
        self.client = OpenAI(
            base_url="https://ark.cn-beijing.volces.com/api/v3",
            api_key=doubao_api_key,
        )
        self.model = model

    # 向豆包发送 prompt 并返回回复内容
    def ask_doubao(self, prompt):
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                    ],
                }
            ],
        )
        return response.choices[0].message.content.strip()
