import asyncio
import socket

# 异步处理客户端连接的函数
async def handle_client(reader, writer):
    addr = writer.get_extra_info('peername')
    print(f"Accepted connection from {addr}")

    while True:
        data = await reader.read(1024)  # 异步读取数据
        if not data:
            break
        print(f"Received data: {data.decode('utf-8')}")
        writer.write(data)  # 异步发送数据
        await writer.drain()  # 等待数据发送完成

    print(f"Closing connection {addr}")
    writer.close()
    await writer.wait_closed()

# 启动服务器
async def start_server():
    server = await asyncio.start_server(handle_client, 'localhost', 12345)
    addr = server.sockets[0].getsockname()
    print(f"Server started on {addr}")

    async with server:
        await server.serve_forever()  # 持续运行服务器

# 运行事件循环
async def main():
    await start_server()

# 启动 asyncio 事件循环
asyncio.run(main())
