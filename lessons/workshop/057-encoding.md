# Binary data and framing

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 057 Network byte order

Encode a length and message type. Compare little-endian output before choosing a wire format.

    >>> import struct
    >>> struct.pack('!HB', 258, 7).hex()
    '010207'

A fixed header is cheap to decode but cannot represent larger lengths. Reject overflow instead of truncating the frame.

    >>> try:
    ...     _ = struct.pack('!HB',65536,1)
    ... except struct.error:
    ...     print("rejected")
    rejected


## 058 Partial frames

Only consume a length-prefixed frame once every payload byte arrives. Preserve the remaining bytes for the next frame.

    >>> def frame(data):
    ...     if len(data)<2 or len(data)<2+int.from_bytes(data[:2],'big'):
    ...         return None, data
    ...     end = 2+int.from_bytes(data[:2],'big')
    ...     return data[2:end], data[end:]
    >>> frame(b'\x00\x03ab'), frame(b'\x00\x03abcd')
    ((None, b'\x00\x03ab'), (b'abc', b'd'))

The parser retains the incomplete tail for the next read. Copying is simple but repeated buffering can be costly. Even the length may be split.

    >>> frame(b'\x01')
    (None, b'\x01')


## 059 Split Unicode characters

Feed a multibyte character across chunk boundaries. An incremental decoder buffers incomplete code points.

    >>> import codecs
    >>> decoder = codecs.getincrementaldecoder('utf8')()
    >>> decoder.decode(b'\xe2'), decoder.decode(b'\x82\xac', final=True)
    ('', '€')

Decoder state bridges reads without reprocessing earlier bytes. A truncated final character is still invalid.

    >>> try:
    ...     _ = codecs.getincrementaldecoder('utf8')().decode(b'\xe2', final=True)
    ... except UnicodeDecodeError:
    ...     print("rejected")
    rejected


## 060 Shared buffer views

Edit a slice without copying its backing bytes. Compare a saved snapshot with the live view.

    >>> data = bytearray(b'abc')
    >>> view = memoryview(data)[1:]
    >>> snapshot = bytes(view)
    >>> view[0] = 120
    >>> bytes(data), snapshot
    (b'axc', b'bc')

A view avoids copying but shares lifetime and prevents resizing the backing array while exported.

    >>> try:
    ...     _ = data.extend(b'z')
    ... except BufferError:
    ...     print("rejected")
    rejected


## 061 Transmission checksums

Compute a checksum in chunks and detect a changed byte. CRC checks accidental corruption and offers no sender authentication.

    >>> from zlib import crc32
    >>> crc = crc32(b'cd',crc32(b'ab'))
    >>> crc == crc32(b'abcd'), crc == crc32(b'abce')
    (True, False)

Streaming CRC combines segments in wire order without retaining the file. Reordering chunks also corrupts the result.

    >>> crc32(b'ab',crc32(b'cd'))==crc
    False
