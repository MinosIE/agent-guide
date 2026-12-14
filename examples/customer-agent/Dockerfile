FROM python:3.12-slim              # 基础镜像：体积小、带 Python 运行时
WORKDIR /app                       # 统一工作目录，避免路径漂移
COPY . .                           # 拷贝项目：零第三方依赖，无需安装步骤
EXPOSE 8000                        # 声明服务端口
CMD ["python3", "app/main.py"]     # 启动服务
