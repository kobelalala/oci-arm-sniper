# Deploy with an AI assistant 用 AI 一键部署

Copy the prompt below into Muse, ChatGPT, Claude, Codex, or any AI agent
with terminal access. It will clone, install, configure, and start the sniper
for you, asking only for the values only you can provide.

把下面提示词复制给 Muse 或其他能执行命令的 AI，它会帮你克隆、安装、配置、启动，只在需要你本人提供的信息处停下来问你。

---

```text
Help me deploy the open-source OCI ARM Sniper on this machine:
https://github.com/kobelalala/oci-arm-sniper

Follow these steps exactly:
1. Clone the repo and run ./install.sh (it only creates a local .venv).
2. Check whether ~/.oci/config and its PEM key exist.
   - If not, walk me through docs/SETUP.md step by step: I create the API
     key in the OCI Console myself and paste the config content to you.
     Never ask me for my Oracle account password.
3. Run the setup wizard (.venv/bin/python src/setup_wizard.py) in
   auto-discover mode. If you cannot run it interactively, ask me for:
   tenancy OCID, availability domain, subnet OCID, image OCID — tell me
   exactly where in the Console to copy each one, validate the format
   (ocid1.tenancy. / ocid1.subnet. / ocid1.image.), then write config.json
   yourself with chmod 600.
4. Default shape: VM.Standard.A1.Flex, 2 OCPU, 12 GB. Confirm with me
   before using larger values (Always Free ceiling is 2 OCPU / 12 GB total since June 2026).
5. Ask whether I want Telegram notifications; if yes, ask for bot token
   and chat id and add them to config.json. If no, leave them blank.
6. Start it in the background (screen/tmux/nohup or systemd), show me the
   first log lines, and tell me how to check progress (tail -f sniper.log)
   and how to stop it.
7. Security rules: never upload my private key, config.json, or tokens
   anywhere; never commit them to git; only Oracle APIs and optionally
   api.telegram.org may be contacted.
```

---

## 中文版

```text
帮我在这台机器上部署开源项目 OCI ARM Sniper：
https://github.com/kobelalala/oci-arm-sniper

严格按以下步骤：
1. 克隆仓库并运行 ./install.sh（只建本地 .venv）。
2. 检查 ~/.oci/config 和 PEM 密钥是否存在。
   - 不存在就按 docs/SETUP.md 一步步带我操作：API 密钥由我在甲骨文
     控制台自己创建，config 内容我粘贴给你。绝不要问我要甲骨文账号密码。
3. 用自动发现模式运行向导（.venv/bin/python src/setup_wizard.py）。
   如果你无法交互运行，就逐个问我要：tenancy OCID、可用域、subnet OCID、
   image OCID——每个都告诉我去控制台哪里复制，并校验格式
   （ocid1.tenancy. / ocid1.subnet. / ocid1.image. 开头），
   然后你来写 config.json 并 chmod 600。
4. 默认配置 VM.Standard.A1.Flex、2 OCPU、12 GB。用更大规格前先问我确认
   （Always Free 上限合计 2 OCPU / 12 GB，2026 年 6 月已砍半）。
5. 问我要不要 Telegram 通知；要就问我要 bot token 和 chat id 写进
   config.json，不要就留空。
6. 后台启动（screen/tmux/nohup 或 systemd），给我看头几行日志，
   并告诉我怎么看进度（tail -f sniper.log）和怎么停止。
7. 安全规则：绝不把我的私钥、config.json、token 上传到任何地方，
   绝不提交进 git；只允许访问甲骨文 API 和可选的 api.telegram.org。
```
