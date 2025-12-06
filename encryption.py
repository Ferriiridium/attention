"""简单加解密工具，封装Fernet，方便保护数据库内容"""
import os
from cryptography.fernet import Fernet
import config


def _load_or_create_key():
    """读取密钥，没有则立即创建"""
    if os.path.exists(config.SECRET_KEY_PATH):
        with open(config.SECRET_KEY_PATH, "rb") as key_file:
            return key_file.read()
    key = Fernet.generate_key()
    os.makedirs(os.path.dirname(config.SECRET_KEY_PATH), exist_ok=True)
    with open(config.SECRET_KEY_PATH, "wb") as key_file:
        key_file.write(key)
    print("[加密] 已生成新的数据库密钥")
    return key


FERNET = Fernet(_load_or_create_key())


def encrypt_text(plain: str) -> bytes:
    """加密文本，返回密文字节"""
    print("[加密] 正在加密敏感信息")
    return FERNET.encrypt(plain.encode("utf-8"))


def decrypt_text(token: bytes) -> str:
    """解密文本，返回原文字串"""
    print("[加密] 正在解密敏感信息")
    return FERNET.decrypt(token).decode("utf-8")
