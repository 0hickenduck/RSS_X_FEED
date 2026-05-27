# VibeFeed 维护手册 (Maintenance Manual)

这份文档记录了系统的维护操作，特别是关于 Twitter/RSSHub 服务的更新与故障排除。

## 1. Twitter 订阅源维护

我们目前采用 **Twitter List (列表)** 策略来订阅推特画师。这种方式最稳定，且能避免触发 Twitter 的速率限制 (Rate Limit)。

### 核心机制
*   **Twitter List**: 你在 Twitter 上维护一个列表（例如 `VibeFeed`），将所有想看的画师加入其中。
*   **RSSHub**: 通过 `/twitter/list/:id` 路由抓取这个列表的更新。
*   **RSS 阅读器**: 只需要订阅这 **一个** 链接，就能看到所有人的更新。

### 关键信息
*   **List ID**: `1996620102326996995`
*   **List URL**: `https://x.com/i/lists/1996620102326996995`
*   **RSS 订阅链接**: `http://localhost:1200/twitter/list/1996620102326996995?media=1`
    *   `media=1` 参数确保只看媒体（图/视频），过滤掉纯文字推文。

---

## 2. 更新 Twitter Token

RSSHub 依赖你的 Twitter 凭证 (`auth_token`) 来抓取数据。如果 Token 过期（例如你修改了密码，或点击了“退出登录”），RSSHub 会报错（通常是 403 或 503）。

### 步骤 1: 获取新 Token
1.  在浏览器中打开 `x.com` 并登录（最好使用创建 List 的那个账号）。
2.  按 `F12` 打开开发者工具。
3.  点击 **Application** (应用) 标签页。
4.  在左侧展开 **Cookies** -> `https://x.com`。
5.  找到名为 `auth_token` 的条目，复制它的 **Value** (一串长字符)。

### 步骤 2: 更新 RSSHub
在 VibeFeed 目录下打开终端 (PowerShell)，依次运行以下命令：

```powershell
# 1. 停止旧容器
docker stop rsshub

# 2. 删除旧容器
docker rm rsshub

# 3. 使用新 Token 启动 (将下面的 YOUR_NEW_TOKEN 替换为你复制的值)
# 注意: 我们已将端口改为 12000 以避免 Windows/Hyper-V 端口保留冲突 (1200-1329 被占用)
docker run -d --name rsshub -p 12000:1200 -e TWITTER_AUTH_TOKEN=YOUR_NEW_TOKEN diygod/rsshub
```

### 步骤 3: 验证
访问 `http://localhost:12000/twitter/list/1996620102326996995?media=1`。如果能看到 XML 内容，说明更新成功。

---

## 3. 常见问题 (Troubleshooting)

### Q: RSS 阅读器显示 "503 Service Unavailable"
*   **原因 1**: Token 过期。 -> **解决方法**: 按上述步骤更新 Token。
*   **原因 2**: 触发了 Rate Limit (速率限制)。 -> **解决方法**: 等待 15-30 分钟。如果你使用的是 List 策略，这种情况很少发生。
*   **原因 3**: Twitter API 变更。 -> **解决方法**: 运行 `docker pull diygod/rsshub:latest` 更新 RSSHub 镜像，然后重启容器。

### Q: 为什么不用 `generate_opml.py` 了？
*   旧的策略是为每个用户生成单独的 RSS 链接。这会导致 RSS 阅读器一次性发起 100+ 个请求，瞬间触发 Twitter 的封锁。
*   现在的 List 策略只需要 1 个请求，非常安全高效。`generate_opml.py` 目前仅作为备用或参考。

---

## 4. 文件清理 (Cleanup)
以下文件是生成过程中产生的临时文件，可以安全删除（如果存在）：
*   `twitter_manual_feeds.opml`
*   `twitter_username_feeds.opml`
*   `twitter_test_ids.opml`
*   `raw_twitter_list.txt`
*   `twitter_usernames_csv.txt`
*   `twitter_ids.csv`
*   `src/tools/process_raw_text.py`
*   `src/tools/extract_usernames_csv.py`
*   `src/tools/extract_ids_csv.py`
