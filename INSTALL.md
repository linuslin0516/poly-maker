# 安装指南 - 虚拟环境设置

## 🚀 快速安装（推荐）

### 方法1：自动化脚本（最简单）

双击运行：
```
setup_env.bat
```

或在命令行运行：
```bash
cd c:\Users\linus\Desktop\poly-maker
setup_env.bat
```

脚本会自动：
1. ✅ 检查Python版本
2. ✅ 创建虚拟环境
3. ✅ 激活虚拟环境
4. ✅ 安装所有依赖
5. ✅ 验证安装

---

## 📋 手动安装步骤

如果你想手动操作或遇到问题：

### 第1步：打开命令行

按 `Win + R`，输入 `cmd`，回车

### 第2步：进入项目目录

```bash
cd c:\Users\linus\Desktop\poly-maker
```

### 第3步：创建虚拟环境

```bash
python -m venv venv
```

**说明：**
- `venv` 是Python自带的虚拟环境工具
- 第一个 `venv` 是命令
- 第二个 `venv` 是虚拟环境文件夹名称

**预期输出：**
- 创建一个 `venv` 文件夹
- 无错误信息

### 第4步：激活虚拟环境

```bash
venv\Scripts\activate
```

**成功标志：**
你的命令提示符前面会出现 `(venv)`：
```
(venv) C:\Users\linus\Desktop\poly-maker>
```

### 第5步：升级pip（可选但推荐）

```bash
python -m pip install --upgrade pip
```

### 第6步：安装依赖

#### 选项A：使用国内镜像（推荐，更快）
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

#### 选项B：使用官方源
```bash
pip install -r requirements.txt
```

**安装时间：**
- 国内镜像：1-3分钟
- 官方源：3-10分钟（取决于网络）

### 第7步：验证安装

```bash
python -c "import web3; import yaml; import dotenv; print('安装成功！')"
```

看到 `安装成功！` 就OK了！

---

## 🎯 后续使用

### 每次使用前激活虚拟环境

```bash
# 进入项目目录
cd c:\Users\linus\Desktop\poly-maker

# 激活虚拟环境
venv\Scripts\activate

# 现在可以运行程序了
python demo.py
```

### 退出虚拟环境

```bash
deactivate
```

---

## ❌ 常见问题

### 问题1：找不到python命令

**错误信息：**
```
'python' 不是内部或外部命令
```

**解决方案：**
1. 安装Python：https://www.python.org/downloads/
2. 安装时勾选 "Add Python to PATH"
3. 重启命令行

### 问题2：venv创建失败

**错误信息：**
```
No module named venv
```

**解决方案：**
```bash
# 重新安装Python，确保勾选了所有组件
# 或者使用pip安装virtualenv
pip install virtualenv
virtualenv venv
```

### 问题3：激活虚拟环境失败

**错误信息：**
```
无法加载文件，因为在此系统上禁止运行脚本
```

**解决方案（PowerShell）：**
```powershell
# 以管理员身份运行PowerShell
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser

# 然后重新激活
venv\Scripts\activate
```

### 问题4：pip安装超时

**错误信息：**
```
ReadTimeoutError
```

**解决方案：**
```bash
# 增加超时时间
pip install -r requirements.txt --timeout 100

# 或使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 问题5：某些包安装失败

**常见失败的包：**
- `py-clob-client` - Polymarket官方客户端

**解决方案：**
```bash
# 单独安装失败的包
pip install py-clob-client --no-cache-dir

# 如果还是失败，可以先跳过
# 系统的演示模式不需要这个包
```

---

## 🔍 验证安装是否成功

运行以下测试脚本：

```bash
# 1. 测试基本导入
python -c "import sys; print(f'Python版本: {sys.version}')"

# 2. 测试web3
python -c "import web3; print(f'Web3版本: {web3.__version__}')"

# 3. 测试完整系统
python demo.py
```

如果 `demo.py` 能正常运行，说明安装成功！

---

## 📦 安装的包列表

```
web3>=6.0.0              # 以太坊交互
eth-account>=0.9.0       # 账户管理
py-clob-client>=0.1.0    # Polymarket客户端
websockets>=12.0         # WebSocket支持
aiohttp>=3.9.0           # 异步HTTP
pandas>=2.0.0            # 数据处理
numpy>=1.24.0            # 数值计算
python-dotenv>=1.0.0     # 环境变量
pyyaml>=6.0              # YAML配置
colorlog>=6.7.0          # 彩色日志
rich>=13.0.0             # 富文本显示
requests>=2.31.0         # HTTP请求
python-dateutil>=2.8.0   # 日期处理
```

总计约 **200MB** 磁盘空间

---

## 💡 虚拟环境的优点

1. **隔离依赖**
   - 不会污染系统Python
   - 每个项目独立环境

2. **版本控制**
   - 明确的依赖版本
   - 避免版本冲突

3. **便于部署**
   - 可以导出requirements.txt
   - 在其他机器上复现环境

4. **安全**
   - 测试不影响其他项目
   - 可以随时删除重建

---

## 🗑️ 删除虚拟环境

如果想重新开始：

```bash
# 退出虚拟环境
deactivate

# 删除venv文件夹
rmdir /s venv

# 重新创建
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

---

## 🎓 虚拟环境命令速查

| 操作 | Windows命令 | 说明 |
|------|------------|------|
| 创建 | `python -m venv venv` | 创建名为venv的虚拟环境 |
| 激活 | `venv\Scripts\activate` | 激活虚拟环境 |
| 退出 | `deactivate` | 退出虚拟环境 |
| 安装包 | `pip install 包名` | 在虚拟环境中安装包 |
| 导出 | `pip freeze > requirements.txt` | 导出依赖列表 |
| 检查 | `pip list` | 查看已安装的包 |

---

## ✅ 下一步

安装完成后：

```bash
# 1. 运行演示看效果
python demo.py

# 2. 估算资金需求
python scripts\estimate_capital.py

# 3. 阅读文档
# 打开 QUICKSTART.md
```

准备好私钥和USDC后，就可以真实运行了！🚀
