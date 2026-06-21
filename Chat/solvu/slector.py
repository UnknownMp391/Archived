import selectors
import socket

# 创建一个默认的 Selector 对象
sel = selectors.DefaultSelector()

# 处理客户端连接的函数
def accept(sock, mask):
    conn, addr = sock.accept()  # 接受新连接
    print(f"Accepted connection from {addr}")
    conn.setblocking(False)  # 设置为非阻塞模式
    sel.register(conn, selectors.EVENT_READ, read)  # 注册可读事件

# 处理客户端数据的函数
def read(conn, mask):
    data = conn.recv(1024)  # 接收数据
    if data:
        print(f"Received data: {data.decode('utf-8')}")
        conn.send(data)  # 回显数据
    else:
        print(f"Closing connection {conn.getpeername()}")
        sel.unregister(conn)  # 取消注册
        conn.close()  # 关闭连接

# 创建服务器 socket
server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_sock.bind(('localhost', 12345))
server_sock.listen(5)
server_sock.setblocking(False)  # 设置为非阻塞模式

# 注册服务器 socket，关注可读事件（新连接）
sel.register(server_sock, selectors.EVENT_READ, accept)

print("Server started on port 12345...")

# 事件循环
while True:
    events = sel.select()  # 监听事件
    for key, mask in events:
        callback = key.data  # 获取注册的回调函数
        callback(key.fileobj, mask)  # 调用回调函数
