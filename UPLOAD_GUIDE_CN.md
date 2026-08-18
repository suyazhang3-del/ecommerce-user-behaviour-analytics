# GitHub 上传指南

## 上传前确认

本公开版本已经排除了数据库密码、真实用户数据、公司原始文件和客户材料。请不要把你电脑里的原始天猫文件夹直接复制进来。

保留以下公开内容即可：

- `README.md`
- `src/`
- `figures/`
- `docs/`
- `data/README.md`
- `.gitignore`
- `.env.example`
- `requirements.txt`
- `requirements-db.txt`

运行 `generate_demo_data.py` 后生成的 `demo_user_behavior.csv` 是合成数据，可以公开。

## 网页上传方式

1. 登录 GitHub，点击右上角 `+`，选择 `New repository`。
2. Repository name 填 `ecommerce-user-behaviour-analytics`。
3. Description 可填：`A sanitised business analytics case study using RF segmentation, K-Means clustering and association rules.`
4. 选择 `Public`，不要额外勾选创建 README。
5. 创建仓库后，点击 `uploading an existing file`。
6. 将本文件夹中的公开文件和文件夹拖入上传区，填写提交说明 `Initial portfolio release`，再点击提交。
7. 上传后打开首页，确认 README 图片均正常显示。

## 个人主页展示

在仓库页面点击 `About` 旁的齿轮，勾选 `Use your GitHub Pages website` 不是必需的。更重要的是把这个仓库设为个人主页的 pinned repository，并把仓库链接放入英文CV项目标题或姓名栏的 Portfolio/GitHub 链接中。

## 绝对不要上传

- `.env`
- 真实数据库地址、用户名或密码
- 公司导出的原始 CSV/Excel 文件
- 可识别的用户 ID、商品明细或客户材料
- 原实习报告、内部截图、数据库备份

如果曾经把密码提交到 GitHub，仅仅删除文件不够；需要立即更换数据库密码，并清理 Git 历史。
