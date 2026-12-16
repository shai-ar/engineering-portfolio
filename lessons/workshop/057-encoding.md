# Binary data and framing

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 057 Network byte order

Encode a length and message type. Compare little-endian output before choosing a wire format.

    >>> import struct
    >>> struct.pack('!HB', 258, 7).hex()
    '010207'

## 058 Partial frames

Only consume a length-prefixed frame once every payload byte arrives. Preserve the remaining bytes for the next frame.

    >>> def frame(data):
    ...     if len(data)<2 or len(data)<2+int.from_bytes(data[:2],'big'):
    ...         return None, data
    ...     end = 2+int.from_bytes(data[:2],'big')
    ...     return data[2:end], data[end:]
    >>> frame(b'\x00\x03ab'), frame(b'\x00\x03abcd')
    ((None, b'\x00\x03ab'), (b'abc', b'd'))

## 059 Split Unicode characters

Feed a multibyte character across chunk boundaries. An incremental decoder buffers incomplete code points.

    >>> import codecs
    >>> decoder = codecs.getincrementaldecoder('utf8')()
    >>> decoder.decode(b'\xe2'), decoder.decode(b'\x82\xac', final=True)
    ('', '€')

## 060 Shared buffer views

Edit a slice without copying its backing bytes. Compare a saved snapshot with the live view.

    >>> data = bytearray(b'abc')
    >>> view = memoryview(data)[1:]
    >>> snapshot = bytes(view)
    >>> view[0] = 120
    >>> bytes(data), snapshot
    (b'axc', b'bc')

## 061 Transmission checksums

Compute a checksum in chunks and detect a changed byte. CRC checks accidental corruption and offers no sender authentication.

    >>> from zlib import crc32
    >>> crc = crc32(b'cd',crc32(b'ab'))
    >>> crc == crc32(b'abcd'), crc == crc32(b'abce')
    (True, False)
