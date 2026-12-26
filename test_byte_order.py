#!/usr/bin/env python3
"""
Test to determine correct byte order for trace data
"""

import struct

# From debug output: b'-11.5TRACE?\r\n#42004z=\xdf\xc2\nY\xdf\xc2\n\xb8\xdd\xc218\xdd\xc24m\xe9\xc2...'
# After header #42004, data starts with: z=\xdf\xc2

data_bytes = bytes.fromhex('7a3ddfc20a59dfc20ab8ddc23138ddc2346de9c2c40cddc2f468e0c2ee39e4c207d2e8c2bbb0e0c27d05efc2d0c8e3c2b9f7e0c2cc5be4c268bce4c273e0e4c2462ee1c23c0ae1c2d732e6c2c5c9e9c25d')

print("Testing byte order for trace data")
print("=" * 60)
print()

# Try big-endian (>f)
print("BIG-ENDIAN (>) - Original format:")
print("-" * 60)
be_vals = []
for i in range(10):
    offset = i * 4
    if offset + 4 <= len(data_bytes):
        val_be = struct.unpack('>f', data_bytes[offset:offset+4])[0]
        be_vals.append(val_be)
        print(f"  Point {i}: {val_be:12.2f} dBm")

print()

# Try little-endian (<f)
print("LITTLE-ENDIAN (<) - Current format:")
print("-" * 60)
le_vals = []
for i in range(10):
    offset = i * 4
    if offset + 4 <= len(data_bytes):
        val_le = struct.unpack('<f', data_bytes[offset:offset+4])[0]
        le_vals.append(val_le)
        print(f"  Point {i}: {val_le:12.2e}")

print()
print()

# Full statistics for big-endian
print("BIG-ENDIAN Full Statistics:")
print("-" * 60)
all_be = []
for i in range(len(data_bytes)//4):
    offset = i * 4
    if offset + 4 <= len(data_bytes):
        val = struct.unpack('>f', data_bytes[offset:offset+4])[0]
        all_be.append(val)

if all_be:
    print(f"  Count: {len(all_be)} values")
    print(f"  Min: {min(all_be):.2f} dBm")
    print(f"  Max: {max(all_be):.2f} dBm")
    print(f"  Avg: {sum(all_be)/len(all_be):.2f} dBm")
    print(f"  Range: {max(all_be) - min(all_be):.2f} dB")
    print()
    print(f"First 10 values: {[f'{v:.2f}' for v in all_be[:10]]}")

print()
print("CONCLUSION:")
print("-" * 60)

# Check which makes sense
be_avg = sum(all_be)/len(all_be) if all_be else 0
be_in_range = all(v > -150 and v < 50 for v in all_be) if all_be else False

print(f"Big-endian average: {be_avg:.2f} dBm")
print(f"All values in dBm range (-150 to +50): {be_in_range}")

if be_in_range and be_avg > -120:
    print()
    print("✓ BIG-ENDIAN is CORRECT format!")
else:
    print()
    print("✗ Format may be incorrect")
