"""Windows current-user DPAPI, no plaintext fallback or secret retrieval through HTTP."""
import ctypes
import os
import tempfile
from ctypes import wintypes
from .config import SECRET_NAMES


class VaultError(Exception):
    pass


class Blob(ctypes.Structure):
    _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_ubyte))]


def _crypt(data, decrypt=False):
    if os.name != "nt":
        raise VaultError("Windows DPAPI unavailable")
    buffer = (ctypes.c_ubyte * len(data)).from_buffer_copy(data)
    source = Blob(len(data), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_ubyte)))
    target = Blob()
    crypt = ctypes.WinDLL("crypt32", use_last_error=True)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.LocalFree.argtypes = [ctypes.c_void_p]
    kernel.LocalFree.restype = ctypes.c_void_p
    func = crypt.CryptUnprotectData if decrypt else crypt.CryptProtectData
    second = ctypes.POINTER(wintypes.LPWSTR) if decrypt else wintypes.LPCWSTR
    func.argtypes = [ctypes.POINTER(Blob), second, ctypes.POINTER(Blob),
                     ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(Blob)]
    func.restype = wintypes.BOOL
    if not func(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(target)):
        raise VaultError("Windows DPAPI failed")
    try:
        return ctypes.string_at(target.pbData, target.cbData)
    finally:
        kernel.LocalFree(ctypes.cast(target.pbData, ctypes.c_void_p))


class Vault:
    def __init__(self, root):
        self.root = root

    def _path(self, name):
        if name not in SECRET_NAMES:
            raise ValueError("Unknown provider")
        return self.root / (name + ".dpapi")

    def set(self, name, value):
        path = self._path(name)
        if not isinstance(value, str) or not 1 <= len(value) <= 8192:
            raise ValueError("Invalid credential length")
        encrypted = _crypt(value.encode("utf-8"))
        with tempfile.NamedTemporaryFile(dir=self.root, delete=False) as f:
            tmp = f.name
            f.write(encrypted)
        try:
            os.replace(tmp, path)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)

    def get(self, name):
        path = self._path(name)
        if not path.exists():
            return None
        return _crypt(path.read_bytes(), decrypt=True).decode("utf-8")

    def delete(self, name):
        self._path(name).unlink(missing_ok=True)

    def status(self):
        # Presence only, not a claim of validity or successful authorization.
        return {name: self._path(name).is_file() for name in SECRET_NAMES}

