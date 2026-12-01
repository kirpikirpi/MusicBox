#!/usr/bin/env python
# -*- coding: utf8 -*-

import RPi.GPIO as GPIO
from mfrc522 import MFRC522

reader = MFRC522()

print(hex(reader.ReadReg(reader.VersionReg)))

def read():
    status, tag_type = reader.Request(reader.PICC_REQIDL)
    if status != reader.MI_OK:
        return None, None

    status, uid = reader.Anticoll()
    if status != reader.MI_OK:
        return None, None

    reader.SelectTag(uid)

    data = bytearray()

    # Read pages 4, 8 and 12
    # Each ReadTag(page) returns 16 bytes (4 pages)
    for page in (4, 8, 12):
        block = reader.ReadTag(page)
        if block:
            data.extend(block)

    text = bytes(data).rstrip(b'\x00').decode("utf-8", errors="ignore")

    return uid, text

uid, text = read()
while uid is None:
    uid, text = read()

print(uid)
print(text)