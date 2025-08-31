# AI知识库系统

一个基于Vue.js + Flask的智能知识库管理系统，支持语义搜索、知识库管理和聚类分析。

## 功能特性

### 🔍 智能语义搜索
- 支持自然语言查询
- 基于FAISS的向量检索
- 知识库优先搜索，无结果时自动联网搜索
- 搜索结果高亮显示

### 📚 知识库管理
- 知识条目增删改查
- 支持多种数据类型（科技、财经、体育、娱乐、政治）
- 批量操作功能
- 数据导入导出

### 📊 聚类分析
- 关键词提取和统计
- 数据可视化展示
- 分类统计图表
- 热点分析

### 🔐 用户认证
- JWT token认证
- 用户注册登录
- 权限控制

## 技术栈

### 前端
- Vue 3 + Composition API
- Element Plus UI组件库
- Vue Router 路由管理
- Axios HTTP客户端
- ECharts 数据可视化

### 后端
- Flask Web框架
- SQLite数据库
- FAISS向量检索
- JWT认证
- 百度搜索API集成

## 项目结构

```
AI实战/
├── backend/                 # 后端代码
│   ├── app_sqlite.py       # 主应用文件
│   ├── config_dev.py       # 配置文件
│   ├── utils/              # 工具模块
│   │   ├── db_sqlite.py    # 数据库操作
│   │   ├── email.py        # 邮件功能
│   │   └── ...
│   └── venv/               # Python虚拟环境
├── frontend/               # 前端代码
│   ├── src/
│   │   ├── views/          # 页面组件
│   │   │   ├── login.vue   # 登录页面
│   │   │   ├── Search.vue  # 搜索页面
│   │   │   ├── KnowledgeList.vue # 知识库管理
│   │   │   └── Cluster.vue # 聚类分析
│   │   ├── utils/          # 工具函数
│   │   │   └── request.js  # HTTP请求配置
│   │   ├── router/         # 路由配置
│   │   └── App.vue         # 主应用组件
│   └── package.json        # 前端依赖
└── README.md              # 项目说明
```

## 安装和运行

### 1. 后端环境配置

```bash
# 进入后端目录
cd backend

# 创建虚拟环境（如果还没有）
python -m venv venv
http://localhost:5000`
# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install flask flask-cors flask-jwt-extended faiss-cpu requests jieba numpy pandas scikit-learn

# 运行后端服务
python app_sqlite.py
```

后端服务将在 ` 启动

### 2. 前端环境配置

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 运行开发服务器
npm run serve
```

前端服务将在 `http://localhost:8080` 启动

### 3. 访问应用

打开浏览器访问 `http://localhost:8080`，使用以下默认账户登录：

- 用户名：

- 密码：123456

或者注册新账户。

## API接口说明

### 用户认证
- `POST /api/user/register` - 用户注册
- `POST /api/user/login` - 用户登录

### 知识库管理
- `GET /api/knowledge/list` - 获取知识库列表
- `POST /api/knowledge/add` - 添加知识条目
- `PUT /api/knowledge/update/:id` - 更新知识条目
- `POST /api/knowledge/delete` - 删除知识条目

### 搜索功能
- `POST /api/knowledge/search` - 语义搜索
- `GET /api/knowledge/cluster` - 聚类分析

## 使用说明

### 1. 登录系统
- 访问登录页面
- 输入用户名和密码
- 点击登录按钮

### 2. 知识库管理
- 在知识库管理页面可以查看所有知识条目
- 支持按类型、时间范围筛选
- 可以添加、编辑、删除知识条目
- 支持批量删除操作

### 3. 智能搜索
- 在搜索页面输入自然语言问题
- 系统会优先从知识库中检索相关内容
- 如果知识库中没有相关结果，会自动联网搜索
- 搜索结果会高亮显示关键词

### 4. 聚类分析
- 在聚类分析页面查看知识库统计信息
- 查看关键词分布和热点分析
- 通过图表直观了解数据分布

## 注意事项

1. 确保后端服务正常运行，前端才能正常使用
2. 首次使用需要注册账户或使用默认账户登录
3. 知识库为空时，搜索功能会依赖联网搜索
4. 建议定期备份数据库文件

## 开发说明

### 添加新的知识条目
1. 在知识库管理页面点击"添加"按钮
2. 填写标题、内容、类型等信息
3. 点击保存即可

### 自定义搜索参数
在搜索页面可以调整以下参数：
- 搜索数量：控制返回结果数量
- 相似度阈值：控制搜索结果的相关性
- 是否启用联网搜索：当知识库无结果时是否自动搜索网络

## 故障排除

### 常见问题

1. **后端启动失败**
   - 检查Python版本（建议3.8+）
   - 确认所有依赖已正确安装
   - 检查端口5000是否被占用

2. **前端启动失败**
   - 检查Node.js版本（建议16+）
   - 确认npm依赖已正确安装
   - 检查端口8080是否被占用

3. **搜索功能异常**
   - 确认后端服务正常运行
   - 检查网络连接（联网搜索需要）
   - 查看浏览器控制台错误信息

4. **数据库问题**
   - 检查数据库文件权限
   - 确认SQLite支持已启用
   - 可以删除数据库文件重新初始化

## 更新日志

### v1.0.0
- 初始版本发布
- 基础的知识库管理功能
- 语义搜索功能
- 聚类分析功能
- 用户认证系统 