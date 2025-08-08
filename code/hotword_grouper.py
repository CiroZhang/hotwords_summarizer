# 规范化中文标题：去除空格及常见标点，只保留字符集合
def normalize_cn(text):
    return set(ch for ch in text if ch.strip() and ch not in "，。！？、 ")


# 计算两个中文标题之间的 Jaccard 相似度
def similarity_cn(title1, title2):
    chars1 = normalize_cn(title1)
    chars2 = normalize_cn(title2)
    if not chars1 or not chars2:
        return 0
    return len(chars1 & chars2) / len(chars1 | chars2)


# 对中文标题列表进行聚类，返回每个标题所属的组编号
def group_titles(titles, threshold=0.5):
    visited = set()                   # 已访问索引集合
    group_ids = [-1] * len(titles)    # 初始化分组列表
    current_group = 0                 # 当前组号

    for i, title in enumerate(titles):
        if i in visited:
            continue

        group_ids[i] = current_group
        visited.add(i)

        for j in range(i + 1, len(titles)):
            if similarity_cn(title, titles[j]) >= threshold:
                group_ids[j] = current_group
                visited.add(j)

        current_group += 1

    return group_ids


def assign_group(data, threshold=0.5):
    groups = group_titles([d['热点词条'] for d in data], threshold)
    for i in range(len(groups)):
        data[i]['分组'] = groups[i]
    return data
