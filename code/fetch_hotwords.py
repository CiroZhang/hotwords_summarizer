from datetime import datetime
import time
import requests
import json


# 将时间戳转换为可读格式（年月日 时:分）
def convert_timestamp(ts):
    if not ts:
        return ""
    ts = int(str(ts)[:13])  # 截取前13位，确保是毫秒级时间戳
    return str(datetime.fromtimestamp(ts / 1000).strftime("%Y-%m-%d %H:%M"))


# 热词数据接口类
class HotWordDatabase:

    def __init__(self, account, token, sign):
        # 接口地址和请求头
        self.url = "https://mf.percent.cn/server/api/hot/leaderboard/history/search"
        self.headers = {
            "Content-Type": "application/json"
        }

        self.account = account
        self.token = token
        self.sign = sign

    # 获取指定频道在指定时间段的热词数据
    def fetch_channel_data(self, start_time, end_time, channel, industry):
        payload = {
            "account": self.account,  # 账号标识
            "token": self.token,  # 访问 token
            "companyId": 1442,
            "time": 1752731020,
            "sign": self.sign,  # 签名（接口校验用）
            "channel": channel,  # 平台，例如“微博”“知乎”等
            "city": "",
            "startTime": start_time,
            "endTime": end_time,
            "eventTime": "",
            "industry": industry,  # 行业分类，这里固定为 6（汽车）
            "pageNo": 1,
            "pageSize": 20,
            "text": "",
            "sort": "default"
        }

        # 发起 POST 请求并返回 JSON 响应
        return requests.post(self.url, headers=self.headers, data=json.dumps(payload)).json()

    # 从多个渠道获取最近 N 小时的热词数据
    def get_hotwords_data(self, hours, channels, industry):
        now = int(time.time() * 1000)  # 当前时间（毫秒）
        before = now - hours * 3600 * 1000  # 计算 N 小时前的时间戳

        all_raw_items = []
        for channel in channels:
            result = self.fetch_channel_data(before, now, channel, industry)
            all_raw_items += result["data"]

        # 清洗并提取需要的字段
        cleaned_data = []
        for item in all_raw_items:
            entry = {
                "热点词条": item["hotWord"],
                "行业": item["industry"],
                "原链接": item["url"],
                "榜单来源": item["hotSource"],
                "最新上榜时间": convert_timestamp(item["currentTime"]),
                "最新下榜时间": convert_timestamp(item["downTime"]),
                "在榜时长": item['onRankMetrics'][item['onRankMetrics'].find("(") + 1: -1],  # 提取括号中的时间长度
                "当前排名": str(item["currentTop"] if item["currentTop"] else ""),
                "最高排名": str(item["highestTop"]),
                "热度峰值": str(item["highestHotValue"]),
                "首次上榜时间": convert_timestamp(item["firstOnListTime"]),
            }
            cleaned_data.append(entry)

        return cleaned_data
