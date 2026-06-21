import asyncio
import selectors
import socket
# 创建一个默认的 Selector 对象
sel = selectors.DefaultSelector()

# 异步事件循环
async def event_loop():
    while True:
        events = sel.select(timeout=0)  # 非阻塞模式
        futures = []
        for key, mask in events:
            callback = key.data
            futures.append(callback(key.fileobj, mask))  # 调用异步回调函数
        for future in futures: await future
        await asyncio.sleep(0.1)

# 异步处理客户端连接的函数
async def handle_client(conn):
    data = conn.recv(1024)
    if data:
        print(f"Received data: {data.decode('utf-8')}")
        conn.send(data)  # 回显数据
    else:
        print("Closing connection")
        sel.unregister(conn)
        conn.close()

# 启动服务器
async def start_server():
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.bind(('localhost', 12345))
    server_sock.listen(5)
    server_sock.setblocking(False)

    sel.register(server_sock, selectors.EVENT_READ, accept)
    print("Server started on port 12345...")

    await event_loop()  # 运行事件循环

# 处理新连接的函数
async def accept(sock, mask):
    conn, addr = sock.accept()
    print(f"Accepted connection from {addr}")
    conn.setblocking(False)
    sel.register(conn, selectors.EVENT_READ, handle_client)

# 运行 asyncio 事件循环
asyncio.run(start_server())
