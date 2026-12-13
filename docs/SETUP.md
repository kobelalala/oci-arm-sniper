# Setup Guide 从零配置（傻瓜式）

## 1. Create an Oracle Cloud account 注册甲骨文云
Sign up at oracle.com/cloud/free. Choose your **home region** carefully — Always Free ARM capacity depends on it and it cannot be changed later.

## 2. Create an API key 创建 API 密钥
1. Log in to the OCI Console.
2. Top-right profile icon -> **My profile** -> **API Keys** -> **Add API Key**.
3. Choose **Generate API Key Pair**, download the **private key** (.pem), then click **Add**.
4. The console shows a config file preview. Click **Copy** and save it as `~/.oci/config` (create the `~/.oci` folder if needed).
5. Move the downloaded private key into `~/.oci/` and make sure the `key_file=` line in the config points to it. Then: `chmod 600 ~/.oci/config ~/.oci/*.pem`

## 3. Create a VCN 创建虚拟网络（如果还没有）
Console -> **Networking -> Virtual Cloud Networks -> Start VCN Wizard** -> "Create VCN with Internet Connectivity" -> Create. Defaults are fine. This gives you a public subnet the wizard can pick.

## 4. Install & run 安装运行
```bash
./install.sh
.venv/bin/python src/setup_wizard.py
./run.sh
```
The wizard lists your availability domains, VCNs, subnets, and Ubuntu ARM images — pick by number. It writes `config.json` locally (chmod 600).

## 5. Keep it running 后台运行
```bash
screen -S sniper ./run.sh     # detach: Ctrl+A, D
# or systemd: see docs/oci-arm-sniper.service
```
Success prints the instance OCID and (if configured) sends a Telegram message. Then SSH in with the public key you provided: `ssh ubuntu@<public-ip>`.
