#!/usr/bin/env python3
"""Lossless image metadata scanner/stripper for JPEG, PNG, WebP.

Usage: imgmeta.py scan|strip <dir>
Removes EXIF, XMP, IPTC, C2PA/JUMBF, text chunks and comments without
re-encoding pixels. Keeps colour profiles (ICC) so colours don't shift.
"""
import os, struct, sys, zlib

AI_MARKERS = [b'c2pa', b'jumbf', b'trainedAlgorithmicMedia', b'compositeWithTrainedAlgorithmicMedia',
              b'DigitalSourceType', b'OpenAI', b'DALL', b'Midjourney', b'Stable Diffusion', b'Firefly',
              b'Gemini', b'Imagen', b'SynthID', b'parameters', b'ChatGPT', b'Adobe Firefly', b'GPT-4o']

def ai_hits(blob):
    low = blob.lower()
    return sorted({m.decode() for m in AI_MARKERS if m.lower() in low})

# ---------------- JPEG ----------------
JPEG_KEEP_APP = {0xE0, 0xE2, 0xEE}  # JFIF, ICC profile, Adobe (colour transform)

def jpeg(data, strip):
    if data[:2] != b'\xff\xd8':
        return None, []
    out, found, i = bytearray(b'\xff\xd8'), [], 2
    while i < len(data):
        if data[i] != 0xFF:
            return None, ['corrupt']
        m = data[i + 1]
        if m == 0xFF:
            i += 1; continue
        if m == 0xDA:  # start of scan: rest is image data
            out += data[i:]; break
        if m in (0xD8, 0x01) or 0xD0 <= m <= 0xD7:
            out += data[i:i + 2]; i += 2; continue
        ln = struct.unpack('>H', data[i + 2:i + 4])[0]
        seg = data[i:i + 2 + ln]
        meta = (0xE0 <= m <= 0xEF and m not in JPEG_KEEP_APP) or m == 0xFE
        if m == 0xE2 and not seg[4:16].startswith(b'ICC_PROFILE'):
            meta = True  # APP2 that isn't ICC (e.g. MPF)
        if meta:
            tag = {0xE1: 'EXIF/XMP', 0xED: 'IPTC', 0xEB: 'C2PA/JUMBF', 0xFE: 'COMMENT'}.get(m, 'APP%d' % (m - 0xE0))
            found.append(tag)
        if not (meta and strip):
            out += seg
        i += 2 + ln
    return bytes(out), found

# ---------------- PNG ----------------
PNG_KEEP = {b'IHDR', b'PLTE', b'IDAT', b'IEND', b'tRNS', b'gAMA', b'cHRM', b'sRGB', b'iCCP',
            b'sBIT', b'pHYs', b'bKGD', b'acTL', b'fcTL', b'fdAT'}

def png(data, strip):
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        return None, []
    out, found, i = bytearray(data[:8]), [], 8
    while i < len(data):
        ln = struct.unpack('>I', data[i:i + 4])[0]
        typ = data[i + 4:i + 8]
        chunk = data[i:i + 12 + ln]
        if typ not in PNG_KEEP:
            found.append(typ.decode('latin1'))
            if not strip:
                out += chunk
        else:
            out += chunk
        i += 12 + ln
        if typ == b'IEND':
            break
    return bytes(out), found

# ---------------- WebP ----------------
WEBP_KEEP = {b'VP8 ', b'VP8L', b'VP8X', b'ALPH', b'ANIM', b'ANMF', b'ICCP'}

def webp(data, strip):
    if data[:4] != b'RIFF' or data[8:12] != b'WEBP':
        return None, []
    chunks, found, i = [], [], 12
    while i + 8 <= len(data):
        typ = data[i:i + 4]
        ln = struct.unpack('<I', data[i + 4:i + 8])[0]
        body = data[i + 8:i + 8 + ln]
        if typ not in WEBP_KEEP:
            found.append(typ.decode('latin1').strip())
            if not strip:
                chunks.append((typ, body))
        else:
            chunks.append((typ, body))
        i += 8 + ln + (ln & 1)
    if strip:
        # clear EXIF (0x08) and XMP (0x04) flags in VP8X
        fixed = []
        for typ, body in chunks:
            if typ == b'VP8X':
                body = bytes([body[0] & ~0x0C]) + body[1:]
            fixed.append((typ, body))
        chunks = fixed
    payload = b''.join(t + struct.pack('<I', len(b)) + b + (b'\x00' if len(b) & 1 else b'') for t, b in chunks)
    return b'RIFF' + struct.pack('<I', 4 + len(payload)) + b'WEBP' + payload, found

HANDLERS = {'.jpg': jpeg, '.jpeg': jpeg, '.png': png, '.webp': webp}

def main():
    mode, root = sys.argv[1], sys.argv[2]
    totals, ai_files, changed, saved = {}, [], 0, 0
    for dp, _, fs in os.walk(root):
        for f in fs:
            ext = os.path.splitext(f)[1].lower()
            if ext not in HANDLERS:
                continue
            p = os.path.join(dp, f)
            data = open(p, 'rb').read()
            hits = ai_hits(data)
            out, found = HANDLERS[ext](data, strip=(mode == 'strip'))
            if out is None:
                print('SKIP (not real %s): %s' % (ext, p)); continue
            for t in found:
                totals[t] = totals.get(t, 0) + 1
            if hits:
                ai_files.append((p, hits))
            if mode == 'strip' and found and out != data:
                open(p, 'wb').write(out)
                changed += 1; saved += len(data) - len(out)
    print('metadata chunks found:', totals or 'none')
    print('files with AI/provenance markers: %d' % len(ai_files))
    for p, h in ai_files[:40]:
        print('  ', p, h)
    if mode == 'strip':
        print('files cleaned: %d, bytes saved: %d' % (changed, saved))

main()
