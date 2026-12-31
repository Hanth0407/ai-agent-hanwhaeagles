# app/rag/doc_loader.py
"""
app/rag/doc_loader.py — MS Word 문서 로더 (.docx, .doc)

두 형식은 이름만 비슷하고 생김새가 전혀 다르다.
  .docx : XML 파일들을 ZIP으로 묶은 것. 본문은 word/document.xml에 있다.
  .doc  : 옛 바이너리 형식(OLE 복합 파일, HWP와 같은 방식).
          본문이 여러 '조각(piece)'으로 나뉘어 있고, 조각의 위치를 적은 표(piece table)가 따로 있다.

※ 두 로더 모두 본문(표 포함)만 읽는다. 머리글·바닥글·각주는 읽지 않는다.
※ Word의 '자동 번호 매기기'로 붙은 번호(예: 자동으로 생긴 "제1조")는 글자가 아니라서 빠진다.

준비: uv add olefile (.doc에만 필요하다)
"""

import struct
import zipfile
from collections.abc import Iterator
from pathlib import Path
from xml.etree import ElementTree

import olefile
from langchain_core.document_loaders import BaseLoader
from langchain_core.documents import Document

# ── .docx ───────────────────────────────────────────────────────
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
# 글상자는 같은 내용이 두 번(새 방식 + 옛 방식) 저장된다. 옛 방식(Fallback)은 건너뛴다.
FALLBACK = "{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback"


class DOCXLoader(BaseLoader):
    """.docx 파일을 읽어 Document 하나를 만든다."""

    def __init__(self, file_path: str | Path):
        self.file_path = Path(file_path)

    def lazy_load(self) -> Iterator[Document]:
        with zipfile.ZipFile(self.file_path) as z:
            root = ElementTree.fromstring(z.read("word/document.xml"))
        text = "\n".join(line for line in self._blocks(root.find(f"{W}body")) if line.strip())
        yield Document(page_content=text, metadata={"source": self.file_path.as_posix()})

    @classmethod
    def _blocks(cls, element) -> Iterator[str]:
        """문단은 한 줄, 표는 행마다 한 줄(칸은 ' | '로 구분)로 내보낸다. 문서 순서를 지킨다."""
        for child in element:
            if child.tag == f"{W}p":
                yield cls._paragraph_text(child)
            elif child.tag == f"{W}tr":
                cells = [" ".join(cls._blocks(cell)).strip() for cell in child.iter(f"{W}tc")]
                yield " | ".join(cells)
            elif child.tag != FALLBACK:
                yield from cls._blocks(child)  # 표(tbl), 콘텐츠 컨트롤(sdt) 등은 안으로 들어간다

    @classmethod
    def _paragraph_text(cls, element) -> str:
        parts = []
        for child in element:
            if child.tag == f"{W}t":
                parts.append(child.text or "")
            elif child.tag == f"{W}tab":
                parts.append("\t")
            elif child.tag in (f"{W}br", f"{W}cr"):
                parts.append("\n")
            elif child.tag == f"{W}p":  # 글상자 안의 문단
                parts.append(cls._paragraph_text(child) + "\n")
            elif child.tag not in (f"{W}pPr", f"{W}rPr", FALLBACK):  # 서식 정보는 건너뛴다
                parts.append(cls._paragraph_text(child))
        return "".join(parts)


# ── .doc ────────────────────────────────────────────────────────
class DOCLoader(BaseLoader):
    """Word 97~2003 형식(.doc) 파일을 읽어 Document 하나를 만든다."""

    def __init__(self, file_path: str | Path):
        self.file_path = Path(file_path)

    def lazy_load(self) -> Iterator[Document]:
        if not olefile.isOleFile(str(self.file_path)):
            raise ValueError(f"Word 97~2003 형식의 .doc 파일이 아니다: {self.file_path}")
        with olefile.OleFileIO(str(self.file_path)) as ole:
            text = self._clean(self._extract_text(ole))
        yield Document(page_content=text, metadata={"source": self.file_path.as_posix()})

    @staticmethod
    def _extract_text(ole: olefile.OleFileIO) -> str:
        if not ole.exists("WordDocument"):
            raise ValueError("Word 문서가 아니다 (WordDocument 스트림이 없다)")
        doc = ole.openstream("WordDocument").read()

        # 머리 부분(FIB): 파일 전체의 안내판. 위치 값은 [MS-DOC] 공개 문서에 정해져 있다.
        ident, version = struct.unpack_from("<HH", doc, 0)
        if ident != 0xA5EC or version < 0xC1:
            raise ValueError("지원하지 않는 Word 형식이다 (Word 97 이상만 읽는다)")
        flags = struct.unpack_from("<H", doc, 0x0A)[0]
        if flags & 0x0100:
            raise ValueError("암호가 걸린 문서는 읽을 수 없다")
        table = ole.openstream("1Table" if flags & 0x0200 else "0Table").read()
        body_length = struct.unpack_from("<i", doc, 0x4C)[0]  # 본문 글자 수
        clx_start, clx_size = struct.unpack_from("<II", doc, 0x01A2)
        clx = table[clx_start : clx_start + clx_size]

        # 앞쪽의 서식 정보(0x01)를 건너뛰면 조각 표(0x02)가 나온다
        pos = 0
        while pos < len(clx) and clx[pos] == 0x01:
            pos += 3 + struct.unpack_from("<H", clx, pos + 1)[0]
        if pos >= len(clx) or clx[pos] != 0x02:
            raise ValueError("본문 조각 표를 찾지 못했다")
        size = struct.unpack_from("<I", clx, pos + 1)[0]
        plc = clx[pos + 5 : pos + 5 + size]

        # 조각 표 = [글자 위치 (n+1)개 × 4바이트] + [조각 정보 n개 × 8바이트]
        count = (len(plc) - 4) // 12
        positions = struct.unpack_from(f"<{count + 1}I", plc, 0)
        pieces = []
        for i in range(count):
            start, end = positions[i], min(positions[i + 1], body_length)
            if start >= end:
                continue
            fc = struct.unpack_from("<I", plc, 4 * (count + 1) + 8 * i + 2)[0]
            if fc & 0x40000000:  # 압축 조각: 글자 하나가 1바이트 (영문·숫자)
                offset = (fc & 0x3FFFFFFF) // 2
                pieces.append(doc[offset : offset + (end - start)].decode("cp1252", errors="replace"))
            else:  # 일반 조각: UTF-16LE, 글자 하나가 2바이트 (한글)
                pieces.append(doc[fc : fc + 2 * (end - start)].decode("utf-16-le", errors="replace"))
        return "".join(pieces)

    @staticmethod
    def _clean(raw: str) -> str:
        """제어 문자를 정리한다."""
        # 표: 칸 끝은 \x07, 행 끝은 \x07\x07 (빈 칸이 있으면 줄이 더 나뉠 수 있다)
        raw = raw.replace("\x07\x07", "\n").replace("\x07", " | ")
        chars = []
        fields = []  # 필드(페이지 번호, 링크 등): True면 명령 부분이라 버린다
        for ch in raw:
            if ch == "\x13":  # 필드 시작
                fields.append(True)
            elif ch == "\x14" and fields:  # 여기부터는 화면에 보이는 결과
                fields[-1] = False
            elif ch == "\x15" and fields:  # 필드 끝
                fields.pop()
            elif any(fields):
                continue
            elif ch in "\n\r\x0b\x0c":  # 표의 행 끝, 문단 끝, 줄바꿈, 쪽 나눔
                chars.append("\n")
            elif ch == "\x1e":  # 줄 바꿈 없는 하이픈
                chars.append("-")
            elif ch == "\t" or ch >= " ":
                chars.append(ch)
        return "\n".join(line.strip() for line in "".join(chars).split("\n") if line.strip())
