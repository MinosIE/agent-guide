# 基础镜像：体积小、带 Python 运行时
FROM python:3.12-slim
# 统一工作目录，避免路径漂移
WORKDIR /app
# 拷贝项目：零第三方依赖，无需安装步骤
COPY . .
# 声明服务端口
EXPOSE 8000
# 启动服务
CMD ["python3", "app/main.py"]
