"""Pure-Python ISO/IEC 18004 QR Code (Byte mode, ECC Level M) SVG generator."""

from typing import List, Tuple

# (version, total_data_cw, [(num_blocks, data_cw_per_block, ecc_cw_per_block), ...], alignment_centers, remainder_bits)
_QR_SPECS = {
    1: (16, [(1, 16, 10)], [], 0),
    2: (28, [(1, 28, 16)], [6, 18], 7),
    3: (44, [(1, 44, 26)], [6, 22], 7),
    4: (64, [(2, 32, 18)], [6, 26], 7),
    5: (86, [(2, 43, 24)], [6, 30], 7),
    6: (108, [(4, 27, 16)], [6, 34], 7),
    7: (124, [(4, 31, 18)], [6, 22, 38], 0),
    8: (154, [(2, 38, 22), (2, 39, 22)], [6, 24, 42], 0),
    9: (182, [(3, 36, 22), (2, 37, 22)], [6, 26, 46], 0),
    10: (216, [(4, 43, 26), (1, 44, 26)], [6, 28, 50], 0),
    11: (254, [(1, 50, 30), (4, 51, 30)], [6, 30, 54], 0),
    12: (290, [(6, 36, 22), (2, 37, 22)], [6, 32, 58], 0),
}

_GF_EXP = [0] * 512
_GF_LOG = [0] * 256
_x = 1
for _i in range(255):
    _GF_EXP[_i] = _x
    _GF_LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _GF_EXP[_i] = _GF_EXP[_i - 255]


def _gf_mul(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return _GF_EXP[_GF_LOG[a] + _GF_LOG[b]]


def _rs_generator_poly(degree: int) -> List[int]:
    poly = [1]
    for i in range(degree):
        next_poly = [0] * (len(poly) + 1)
        factor = _GF_EXP[i]
        for idx, coeff in enumerate(poly):
            next_poly[idx] ^= coeff
            next_poly[idx + 1] ^= _gf_mul(coeff, factor)
        poly = next_poly
    return poly


def _rs_remainder(data: List[int], ecc_len: int) -> List[int]:
    gen = _rs_generator_poly(ecc_len)
    rem = list(data) + [0] * ecc_len
    for i in range(len(data)):
        coef = rem[i]
        if coef != 0:
            for j in range(1, len(gen)):
                rem[i + j] ^= _gf_mul(gen[j], coef)
    return rem[len(data):]


def _select_version(byte_len: int) -> int:
    for version in range(1, 13):
        count_bits = 8 if version <= 9 else 16
        capacity_bytes = (_QR_SPECS[version][0] * 8 - 4 - count_bits) // 8
        if byte_len <= capacity_bytes:
            return version
    raise ValueError("QR payload too long (max 287 UTF-8 bytes).")


def _encode_data_codewords(payload: bytes, version: int) -> List[int]:
    total_data_cw = _QR_SPECS[version][0]
    count_bits = 8 if version <= 9 else 16

    bits: List[int] = []

    def append_bits(val: int, width: int) -> None:
        for shift in range(width - 1, -1, -1):
            bits.append((val >> shift) & 1)

    append_bits(0b0100, 4)  # Byte mode
    append_bits(len(payload), count_bits)
    for byte in payload:
        append_bits(byte, 8)

    max_bits = total_data_cw * 8
    terminator = min(4, max_bits - len(bits))
    bits.extend([0] * terminator)

    while len(bits) % 8 != 0:
        bits.append(0)

    codewords: List[int] = []
    for i in range(0, len(bits), 8):
        val = 0
        for b in bits[i : i + 8]:
            val = (val << 1) | b
        codewords.append(val)

    pad_bytes = (0xEC, 0x11)
    pad_idx = 0
    while len(codewords) < total_data_cw:
        codewords.append(pad_bytes[pad_idx % 2])
        pad_idx += 1

    return codewords


def _interleave_blocks(data_cw: List[int], version: int) -> List[int]:
    _, block_groups, _, remainder_bits = _QR_SPECS[version]
    data_blocks: List[List[int]] = []
    ecc_blocks: List[List[int]] = []

    offset = 0
    for count, data_len, ecc_len in block_groups:
        for _ in range(count):
            block = data_cw[offset : offset + data_len]
            offset += data_len
            data_blocks.append(block)
            ecc_blocks.append(_rs_remainder(block, ecc_len))

    result_cw: List[int] = []
    max_data_len = max(len(b) for b in data_blocks)
    for i in range(max_data_len):
        for block in data_blocks:
            if i < len(block):
                result_cw.append(block[i])

    max_ecc_len = max(len(b) for b in ecc_blocks)
    for i in range(max_ecc_len):
        for block in ecc_blocks:
            if i < len(block):
                result_cw.append(block[i])

    bits: List[int] = []
    for cw in result_cw:
        for shift in range(7, -1, -1):
            bits.append((cw >> shift) & 1)
    bits.extend([0] * remainder_bits)
    return bits


def _bch_format_bits(mask: int) -> int:
    # ECC Level M = 0b00
    data = (0b00 << 3) | mask
    d = data << 10
    gen = 0b10100110111
    for shift in range(14, 9, -1):
        if (d >> shift) & 1:
            d ^= gen << (shift - 10)
    return ((data << 10) | d) ^ 0b101010000010010


def _bch_version_bits(version: int) -> int:
    d = version << 12
    gen = 0b1111100100101
    for shift in range(17, 11, -1):
        if (d >> shift) & 1:
            d ^= gen << (shift - 12)
    return (version << 12) | d


def _build_base_matrix(version: int) -> Tuple[List[List[int]], List[List[bool]]]:
    size = version * 4 + 17
    matrix = [[0] * size for _ in range(size)]
    is_func = [[False] * size for _ in range(size)]

    def set_func(r: int, c: int, val: int) -> None:
        matrix[r][c] = val
        is_func[r][c] = True

    def place_finder(top: int, left: int) -> None:
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = top + dr, left + dc
                if not (0 <= r < size and 0 <= c < size):
                    continue
                if 0 <= dr <= 6 and 0 <= dc <= 6:
                    dark = (
                        dr in (0, 6)
                        or dc in (0, 6)
                        or (2 <= dr <= 4 and 2 <= dc <= 4)
                    )
                    set_func(r, c, 1 if dark else 0)
                else:
                    set_func(r, c, 0)

    place_finder(0, 0)
    place_finder(0, size - 7)
    place_finder(size - 7, 0)

    # Alignment patterns
    centers = _QR_SPECS[version][2]
    for r_center in centers:
        for c_center in centers:
            if (r_center == 6 and c_center == 6) or (
                r_center == 6 and c_center == size - 7
            ) or (r_center == size - 7 and c_center == 6):
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    dark = max(abs(dr), abs(dc)) in (0, 2)
                    set_func(r_center + dr, c_center + dc, 1 if dark else 0)

    # Timing patterns
    for i in range(8, size - 8):
        bit = 1 if i % 2 == 0 else 0
        if not is_func[6][i]:
            set_func(6, i, bit)
        if not is_func[i][6]:
            set_func(i, 6, bit)

    # Dark module
    set_func(size - 8, 8, 1)

    # Reserve format info areas
    for i in range(9):
        if not is_func[8][i]:
            set_func(8, i, 0)
        if not is_func[i][8]:
            set_func(i, 8, 0)
    for i in range(8):
        set_func(8, size - 1 - i, 0)
        if i < 7:
            set_func(size - 1 - i, 8, 0)

    # Version info for v >= 7
    if version >= 7:
        ver_bits = _bch_version_bits(version)
        for i in range(18):
            bit = (ver_bits >> i) & 1
            r = i // 3
            c = size - 11 + (i % 3)
            set_func(r, c, bit)
            set_func(c, r, bit)

    return matrix, is_func


def _place_data_bits(
    matrix: List[List[int]], is_func: List[List[bool]], bits: List[int]
) -> None:
    size = len(matrix)
    bit_idx = 0
    col = size - 1
    upward = True

    while col > 0:
        if col == 6:
            col -= 1
        row_range = range(size - 1, -1, -1) if upward else range(size)
        for row in row_range:
            for dc in (0, -1):
                c = col + dc
                if not is_func[row][c]:
                    matrix[row][c] = bits[bit_idx] if bit_idx < len(bits) else 0
                    bit_idx += 1
        upward = not upward
        col -= 2


def _mask_bit(mask: int, r: int, c: int) -> bool:
    if mask == 0:
        return (r + c) % 2 == 0
    if mask == 1:
        return r % 2 == 0
    if mask == 2:
        return c % 3 == 0
    if mask == 3:
        return (r + c) % 3 == 0
    if mask == 4:
        return (r // 2 + c // 3) % 2 == 0
    if mask == 5:
        return (r * c) % 2 + (r * c) % 3 == 0
    if mask == 6:
        return ((r * c) % 2 + (r * c) % 3) % 2 == 0
    return ((r + c) % 2 + (r * c) % 3) % 2 == 0


def _apply_format_info(matrix: List[List[int]], mask: int) -> None:
    size = len(matrix)
    fmt = _bch_format_bits(mask)
    for i in range(15):
        bit = (fmt >> i) & 1
        if i < 6:
            matrix[8][i] = bit
        elif i < 8:
            matrix[8][i + 1] = bit
        else:
            matrix[14 - i][8] = bit

        if i < 8:
            matrix[size - 1 - i][8] = bit
        elif i == 8:
            matrix[8][size - 8] = bit
        else:
            matrix[8][size - 15 + i] = bit


def _penalty_score(matrix: List[List[int]]) -> int:
    size = len(matrix)
    score = 0

    for r in range(size):
        run = 1
        for c in range(1, size):
            if matrix[r][c] == matrix[r][c - 1]:
                run += 1
                if run == 5:
                    score += 3
                elif run > 5:
                    score += 1
            else:
                run = 1

    for c in range(size):
        run = 1
        for r in range(1, size):
            if matrix[r][c] == matrix[r - 1][c]:
                run += 1
                if run == 5:
                    score += 3
                elif run > 5:
                    score += 1
            else:
                run = 1

    for r in range(size - 1):
        for c in range(size - 1):
            total = (
                matrix[r][c]
                + matrix[r][c + 1]
                + matrix[r + 1][c]
                + matrix[r + 1][c + 1]
            )
            if total in (0, 4):
                score += 3

    dark_count = sum(sum(row) for row in matrix)
    pct = (dark_count * 100) // (size * size)
    prev5 = abs(pct - (pct % 5) - 50) // 5
    next5 = abs(pct - (pct % 5) + 5 - 50) // 5
    score += min(prev5, next5) * 10
    return score


def generate_qr_matrix(text: str) -> List[List[int]]:
    """Encode a UTF-8 string into a 2D QR code matrix (1=dark, 0=light)."""
    payload = text.encode("utf-8")
    version = _select_version(len(payload))
    data_cw = _encode_data_codewords(payload, version)
    bits = _interleave_blocks(data_cw, version)

    base_matrix, is_func = _build_base_matrix(version)
    _place_data_bits(base_matrix, is_func, bits)

    best_matrix = None
    best_score = None
    size = len(base_matrix)

    for mask in range(8):
        candidate = [row[:] for row in base_matrix]
        for r in range(size):
            for c in range(size):
                if not is_func[r][c] and _mask_bit(mask, r, c):
                    candidate[r][c] ^= 1
        _apply_format_info(candidate, mask)
        score = _penalty_score(candidate)
        if best_score is None or score < best_score:
            best_score = score
            best_matrix = candidate

    return best_matrix


def render_qr_svg(
    text: str,
    scale: int = 6,
    border: int = 3,
    dark_color: str = "#0f172a",
    light_color: str = "#ffffff",
) -> str:
    """Render a crisp, scannable QR code as an SVG string."""
    matrix = generate_qr_matrix(text)
    size = len(matrix)
    dim = (size + border * 2) * scale

    paths = []
    for r, row in enumerate(matrix):
        for c, cell in enumerate(row):
            if cell:
                x = (c + border) * scale
                y = (r + border) * scale
                paths.append(f"M{x},{y}h{scale}v{scale}h-{scale}z")

    path_data = "".join(paths)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {dim} {dim}" '
        f'width="{dim}" height="{dim}" shape-rendering="crispEdges" role="img" '
        f'aria-label="Event Registration QR Pass">'
        f'<rect width="100%" height="100%" fill="{light_color}"/>'
        f'<path d="{path_data}" fill="{dark_color}"/>'
        f"</svg>"
    )
