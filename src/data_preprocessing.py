import csv
import re
from pathlib import Path


def clean_text(text):
    """Làm sạch text cơ bản: chữ thường, bỏ ký tự đặc biệt, bỏ khoảng trắng thừa."""
    if text is None or text != text:
        return ""

    text = str(text).lower()
    # Giữ chữ cái tiếng Việt, chữ Latin, chữ số và khoảng trắng.
    text = re.sub(r"[^0-9a-zA-ZÀ-ỹ\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def normalize_repeated_characters(text):
    """Chuẩn hóa ký tự bị kéo dài, ví dụ: okkkk -> ok, nhanhhhh -> nhanh."""
    if text is None or text != text:
        return ""

    text = str(text)
    return re.sub(r"(.)\1{2,}", r"\1", text)


def normalize_slang(text, slang_dict):
    """Thay thế từ viết tắt theo slang_dict ở mức token."""
    if text is None or text != text:
        return ""

    if not slang_dict:
        return str(text)

    normalized_tokens = []
    for token in str(text).split():
        normalized_tokens.append(slang_dict.get(token.lower(), token))

    return " ".join(normalized_tokens)


def load_slang_dictionary(path):
    """Đọc file CSV từ điển slang với hai cột: slang, normalized."""
    dictionary_path = Path(path)
    if not dictionary_path.exists():
        raise FileNotFoundError(f"Không tìm thấy file slang dictionary: {dictionary_path}")

    slang_dict = {}
    with dictionary_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames:
            return slang_dict

        for row in reader:
            slang = (row.get("slang") or "").strip().lower()
            normalized = (row.get("normalized") or "").strip().lower()
            if slang and normalized:
                slang_dict[slang] = normalized

    return slang_dict
