import requests


# 用于操作飞书多维表格（Bitable）的类
class SheetEditor:
    def __init__(self, input_url, APP_ID, APP_SECRET):
        self.input_url = input_url  # 飞书表格链接
        self.APP_ID = APP_ID  # 应用 ID
        self.APP_SECRET = APP_SECRET  # 应用密钥

        self.APP_TOKEN = input_url[input_url.find("/base/") + 6:input_url.find("?table=")]
        self.TABLE_ID = input_url[input_url.find("table=") + 6: input_url.find("&view=")]

        self.base_url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{self.APP_TOKEN}/tables/{self.TABLE_ID}"
        self.headers = None  # 请求头
        self.TENANT_TOKEN = None  # 飞书租户级 token

        self.setup()  # 初始化参数

    # 初始化函数，获取 base_url、token 和 headers
    def setup(self):
        self.TENANT_TOKEN = self.get_tenant_token(self.APP_ID, self.APP_SECRET)
        self.headers = self.get_header()

        fields = self.get_existing_fields()
        if "父记录" not in fields:
            print("字段 '父记录' 不存在，正在创建...")
            payload = {
                "field_name": "父记录",
                "type": 18,
                "property": {
                    "multiple": False,
                    "table_id": self.TABLE_ID
                }
            }

            requests.post(f"{self.base_url}/fields", headers=self.headers, json=payload)

    # 获取租户级 access token
    def get_tenant_token(self, APP_ID, APP_SECRET):
        resp = requests.post(
            "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal/",
            json={"app_id": APP_ID, "app_secret": APP_SECRET}
        )
        return resp.json()["tenant_access_token"]

    # 构造请求头
    def get_header(self):
        return {
            "Authorization": f"Bearer {self.TENANT_TOKEN}",
            "Content-Type": "application/json"
        }

    # 获取当前表格中的所有记录（返回记录列表）
    def return_table(self):
        resp = requests.get(f"{self.base_url}/records", headers=self.headers)
        records = resp.json()
        if records["data"]["total"] == 0:
            return []
        return records["data"]["items"]

    # 清空表格中的所有记录
    def clear_table(self):
        table = self.return_table()
        if table:
            ids = [rec["record_id"] for rec in table]
            requests.post(
                f"{self.base_url}/records/batch_delete",
                headers=self.headers,
                json={"records": ids}
            )

    # 批量添加主记录
    def add_records(self, contents):
        payload = {
            "records": [{"fields": content} for content in contents]
        }
        requests.post(f"{self.base_url}/records/batch_create", headers=self.headers, json=payload)

    # 添加子记录（内容需包含父记录索引信息）
    def add_sub_record(self, contents, groups):
        table = self.return_table()
        for i in range(min(len(contents), len(groups))):
            contents[i]["父记录"] = [table[groups[i]]["record_id"]]
        self.add_records(contents)

    # 获取当前表格字段名集合
    def get_existing_fields(self):
        resp = requests.get(f"{self.base_url}/fields", headers=self.headers)
        fields_info = resp.json()
        return {field["field_name"]: field["field_id"] for field in fields_info["data"]["items"]}


    # 创建一个新字段（默认为文本类型）
    def create_field(self, field_name):
        payload = {
            "field_name": field_name,
            "type": 1  # 文本类型，type=1 表示单行文本
        }
        requests.post(f"{self.base_url}/fields", headers=self.headers, json=payload)

    # 更新整个表格内容：清空旧数据 → 添加主记录 → 添加子记录
    def update_sheet(self, contents):
        self.clear_table()
        existing_fields = self.get_existing_fields()

        # 收集所有字段名
        all_keys = set()
        for content in contents:
            all_keys.update(content.keys())

        # 检查并创建缺失字段
        for key in all_keys:
            if key not in existing_fields and key != "分组":
                print(f"字段 '{key}' 不存在，正在创建...")
                self.create_field(key)


        base_records = []  # 主记录列表
        sub_records = []  # 子记录列表
        groups = []  # 子记录对应的主记录索引

        for content in contents:
            group = content.pop("分组")  # 提取分组字段
            if group >= len(base_records):
                base_records.append(content)
            else:
                sub_records.append(content)
                groups.append(group)

        self.add_records(base_records)
        self.add_sub_record(sub_records, groups)
