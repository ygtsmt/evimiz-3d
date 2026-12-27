"""Blender'in icindeki Intel Open Image Denoise kutuphanesini dogrudan kullanir (RT, HDR)."""
import ctypes as C, glob
import numpy as np
_l = None


def _lib():
    global _l
    if _l is None:
        p = sorted(glob.glob("/Applications/Blender.app/Contents/Resources/lib/libOpenImageDenoise*.dylib"), key=len)
        p = [x for x in p if "core" not in x and "device" not in x][0]
        l = C.CDLL(p); V = C.c_void_p
        for n, r, a in [("oidnNewDevice", V, [C.c_int]), ("oidnCommitDevice", None, [V]), ("oidnNewFilter", V, [V, C.c_char_p]), ("oidnNewBuffer", V, [V, C.c_size_t]), ("oidnGetBufferData", V, [V]),
                        ("oidnSetFilterImage", None, [V, C.c_char_p, V, C.c_int] + [C.c_size_t] * 5), ("oidnSetFilterBool", None, [V, C.c_char_p, C.c_bool]), ("oidnCommitFilter", None, [V]), ("oidnExecuteFilter", None, [V]),
                        ("oidnGetDeviceError", C.c_int, [V, C.POINTER(C.c_char_p)]), ("oidnReleaseFilter", None, [V]), ("oidnReleaseBuffer", None, [V])]:
            f = getattr(l, n); f.restype = r; f.argtypes = a
        d = l.oidnNewDevice(1); l.oidnCommitDevice(d); _l = (l, d)   # 1 = CPU
    return _l


def temizle(a, tur=b"RT"):
    l, d = _lib(); a = np.ascontiguousarray(a, np.float32); H, W = a.shape[:2]; n = a.nbytes
    b, o = l.oidnNewBuffer(d, n), l.oidnNewBuffer(d, n); C.memmove(l.oidnGetBufferData(b), a.ctypes.data, n)
    f = l.oidnNewFilter(d, tur)
    l.oidnSetFilterImage(f, b"color", b, 3, W, H, 0, 0, 0); l.oidnSetFilterImage(f, b"output", o, 3, W, H, 0, 0, 0)   # 3 = FLOAT3
    if tur == b"RT":
        l.oidnSetFilterBool(f, b"hdr", True)
    l.oidnCommitFilter(f); l.oidnExecuteFilter(f); e = C.c_char_p()
    if l.oidnGetDeviceError(d, C.byref(e)):
        raise RuntimeError(e.value)
    r = np.empty_like(a); C.memmove(r.ctypes.data, l.oidnGetBufferData(o), n); l.oidnReleaseFilter(f); l.oidnReleaseBuffer(b); l.oidnReleaseBuffer(o)
    return r
