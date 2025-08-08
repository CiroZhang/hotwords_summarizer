import time
import json
import os
import sys
from doubao_pipeline import DouBao, load_prompt
from feishu_editor import SheetEditor
from fetch_hotwords import HotWordDatabase
from hotword_grouper import assign_group

# === 兼容打包后路径 ===
def resource_path(relative_path):
    """返回资源的绝对路径，兼容PyInstaller打包的只读资源"""
    base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)

# === 当前运行目录（可写入文件） ===
CURRENT_DIR = os.path.dirname(os.path.abspath(sys.argv[0]))

def load_config(filename="config.json"):
    config_path = os.path.join(CURRENT_DIR, filename)
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"配置文件未找到: {config_path}")
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)

# === 加载配置 ===
config = load_config()

data_account = config["数据库account"]
data_token = config["数据库token"]
data_sign = config["数据库sign"]

APP_ID = config["飞书APP_ID"]
APP_SECRET = config["飞书APP_SECRET"]
input_url = config["飞书表单网站"]

DOUBAO_API = config["豆包_API_密钥"]
model = config["豆包大模型"]
blocked_columns = config["豆包大模型屏蔽数据"] + ['父记录']

# === 初始化组件 ===
doubao = DouBao(DOUBAO_API, model)
reader = HotWordDatabase(data_account, data_token, data_sign)
writer = SheetEditor(input_url, APP_ID, APP_SECRET)

# === 配置参数 ===
channels = config["热点频道"]
industry = config["企业标签"]
hours = config["查询过去几小时的热词"]
interval_hours = config["每隔多少小时更新"]

# === 可编辑目录路径 ===
template_dir = os.path.join(CURRENT_DIR, "提示词模板")
output_prompt_dir = os.path.join(CURRENT_DIR, "测试模型提示词")
output_response_dir = os.path.join(CURRENT_DIR, "测试模型复回内容")

# === 主处理流程 ===
while True:
    print("---------------------------------------------------------------------")
    print(f"⏱️ 正在执行数据刷新任务：{time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("---------------------------------------------------------------------")

    print("正在读取数据。。。")
    data = reader.get_hotwords_data(hours, channels, industry)
    data = assign_group(data)
    writer.update_sheet(data)

    for filename in sorted(os.listdir(template_dir)):
        if not filename.endswith(".txt"):
            continue

        name = filename[:-4]
        if "." in name:
            name = name.split(".")[1]

        print(f"正在问大模型{name}问题。。。")
        template_path = os.path.join(template_dir, filename)
        prompt = load_prompt(template_path, data, blocked_columns)

        # 保存 prompt
        os.makedirs(output_prompt_dir, exist_ok=True)
        with open(os.path.join(output_prompt_dir, f"测试_{name}.txt"), "w", encoding="utf-8") as f:
            f.write(prompt)

        raw_responses = doubao.ask_doubao(prompt)

        # 保存原始响应
        os.makedirs(output_response_dir, exist_ok=True)
        with open(os.path.join(output_response_dir, f"测试_{name}.txt"), "w", encoding="utf-8") as f:
            f.write(raw_responses)

        responses = raw_responses.split("\n")
        print(f"正在把{name}大模型结果写入飞书表格。。。")
        for i in range(min(len(responses), len(data))):
            title = data[i]["热点词条"]
            if responses[i].startswith(title):
                responses[i] = responses[i][len(title):].lstrip("：:，, ")

            data[i][f"{name}"] = responses[i]

        data = assign_group(data)
        writer.update_sheet(data)

    print("---------------------------------------------------------------------")
    print(f"✅ 写入完成，等待{interval_hours}小时后更新")
    print(f"本次任务完成时间：{time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("---------------------------------------------------------------------")

    time.sleep(interval_hours * 3600)
