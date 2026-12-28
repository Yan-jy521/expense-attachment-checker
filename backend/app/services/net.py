"""网络地址工具：给管理端生成"手机可打开"的完整链接。"""

from __future__ import annotations

import socket


def lan_ip() -> str:
    """返回本机在局域网中的 IPv4 地址；取不到时返回空串。

    用 UDP connect 只查询路由选中的本地地址，不会真的发包；
    目标地址用 RFC 5737 的 TEST-NET-1（192.0.2.0/24，保留仅用于文档）。
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("192.0.2.1", 9))
        return str(sock.getsockname()[0])
    except OSError:
        return ""
    finally:
        sock.close()
