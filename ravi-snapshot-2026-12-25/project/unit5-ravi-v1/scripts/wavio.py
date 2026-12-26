"""Float/PCM WAV slice reader + float32 writer (no soundfile on this VM)."""
import struct, numpy as np


def info(path):
    with open(path, 'rb') as f:
        assert f.read(4) == b'RIFF'; f.read(4); assert f.read(4) == b'WAVE'
        fmt = None
        while True:
            hdr = f.read(8)
            if len(hdr) < 8: raise ValueError('no data chunk')
            cid, size = hdr[:4], struct.unpack('<I', hdr[4:])[0]
            if cid == b'fmt ':
                d = f.read(size); tag, ch, sr, _, _, bits = struct.unpack('<HHIIHH', d[:16])
                if tag == 0xFFFE: tag = struct.unpack('<H', d[24:26])[0]
                fmt = (tag, ch, sr, bits)
            elif cid == b'data':
                return dict(tag=fmt[0], ch=fmt[1], sr=fmt[2], bits=fmt[3], offset=f.tell(), nframes=size // (fmt[1] * fmt[3] // 8))
            else:
                f.seek(size + (size & 1), 1)


def read(path, start=0, frames=None):
    i = info(path); bps = i['bits'] // 8
    n = i['nframes'] - start if frames is None else frames
    with open(path, 'rb') as f:
        f.seek(i['offset'] + start * i['ch'] * bps); b = f.read(n * i['ch'] * bps)
    if i['tag'] == 3: a = np.frombuffer(b, '<f4' if bps == 4 else '<f8').astype(np.float64)
    elif bps == 2: a = np.frombuffer(b, '<i2') / 32768.0
    elif bps == 3:
        u = np.frombuffer(b, 'u1').reshape(-1, 3).astype(np.int32); v = u[:, 0] | (u[:, 1] << 8) | (u[:, 2] << 16)
        a = np.where(v >= 1 << 23, v - (1 << 24), v) / 8388608.0
    else: a = np.frombuffer(b, '<i4') / 2147483648.0
    return a.reshape(-1, i['ch']), i['sr']


def write_f32(path, x, sr=48000):
    x = np.asarray(x, dtype='<f4'); ch = x.shape[1]; data = x.tobytes()
    with open(path, 'wb') as f:
        f.write(b'RIFF' + struct.pack('<I', 36 + len(data)) + b'WAVE')
        f.write(b'fmt ' + struct.pack('<IHHIIHH', 16, 3, ch, sr, sr * ch * 4, ch * 4, 32))
        f.write(b'data' + struct.pack('<I', len(data)) + data)
