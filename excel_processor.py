# -*- coding: utf-8 -*-
"""
엑셀 데이터 자동화 처리 프로그램
원본 파일을 수정하지 않고 데이터를 추출하여 새로운 양식으로 정리한다.
"""

import sys
import io
import shutil
import logging
from datetime import datetime, date

# Windows exe 환경에서 한글 출력을 위한 UTF-8 강제 설정
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
sys.stdin  = io.TextIOWrapper(sys.stdin.buffer,  encoding="utf-8")
from pathlib import Path

import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill


# ============================================================
# [사용자 설정 영역] - 프로젝트에 맞게 이 부분만 수정하세요
# ============================================================

# 원본 파일 폴더 경로 (None 이면 실행 시 직접 입력)
원본_폴더 = None

# 결과 엑셀 파일을 저장할 하위 폴더명
결과_폴더명 = "결과"

# 처리 완료된 원본 파일을 이동할 하위 폴더명 (None 이면 이동 안 함)
완료_폴더명 = "처리완료"

# 추출할 데이터 항목 정의
# - 이름 : 결과 파일의 컬럼 헤더명
# - 시트 : 원본 파일에서 읽을 시트명 (None 이면 첫 번째 시트)
# - 셀   : 데이터가 있는 셀 주소 (예: "B3")
# - 타입 : "날짜" → YYYY-MM-DD 변환 / "금액" → 천단위 콤마 / None → 그대로
추출_항목_설정 = [
    {"이름": "거래처명",  "시트": None, "셀": "B2", "타입": None},
    {"이름": "거래일자",  "시트": None, "셀": "B3", "타입": "날짜"},
    {"이름": "품목",      "시트": None, "셀": "B4", "타입": None},
    {"이름": "수량",      "시트": None, "셀": "B5", "타입": None},
    {"이름": "단가",      "시트": None, "셀": "B6", "타입": "금액"},
    {"이름": "합계금액",  "시트": None, "셀": "B7", "타입": "금액"},
    {"이름": "담당자",    "시트": None, "셀": "B8", "타입": None},
]

# ============================================================


def 로그_설정(결과_경로: Path) -> str:
    """로그를 파일과 콘솔에 동시에 출력하도록 설정"""
    로그_파일명 = str(결과_경로 / f"처리로그_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(로그_파일명, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )
    return 로그_파일명


def 날짜_변환(원본값) -> str:
    """다양한 날짜 형식을 YYYY-MM-DD 문자열로 통일"""
    if isinstance(원본값, (datetime, date)):
        return 원본값.strftime("%Y-%m-%d")

    문자열값 = str(원본값).strip() if 원본값 is not None else ""
    if not 문자열값:
        return ""

    지원_형식 = ["%Y/%m/%d", "%Y.%m.%d", "%Y%m%d", "%m/%d/%Y", "%d/%m/%Y"]
    for 형식 in 지원_형식:
        try:
            return datetime.strptime(문자열값, 형식).strftime("%Y-%m-%d")
        except ValueError:
            continue

    return 문자열값  # 변환 실패 시 원본 반환


def 금액_변환(원본값) -> str:
    """숫자에 천단위 콤마를 적용한 문자열로 변환"""
    try:
        숫자 = float(str(원본값).replace(",", "").replace(" ", ""))
        return f"{숫자:,.0f}"
    except (ValueError, TypeError):
        return str(원본값) if 원본값 is not None else ""


def 셀_값_읽기(시트, 셀_주소: str, 타입) -> str:
    """지정 셀 값을 읽어 타입에 따라 변환 후 반환"""
    원본값 = 시트[셀_주소].value

    if 타입 == "날짜":
        return 날짜_변환(원본값)
    elif 타입 == "금액":
        return 금액_변환(원본값)
    else:
        return str(원본값).strip() if 원본값 is not None else ""


def 파일에서_데이터_추출(원본_파일경로: Path, 항목_설정: list) -> dict:
    """
    원본 파일의 복사본을 열어 데이터를 추출한다.
    원본 파일은 절대 수정하지 않는다.
    """
    복사본_경로 = 원본_파일경로.with_name("__임시작업__" + 원본_파일경로.name)

    try:
        shutil.copy2(원본_파일경로, 복사본_경로)
        워크북 = openpyxl.load_workbook(복사본_경로, data_only=True)

        추출_결과 = {}
        for 항목 in 항목_설정:
            시트명 = 항목["시트"]

            if 시트명 is None:
                시트 = 워크북.active
            elif 시트명 in 워크북.sheetnames:
                시트 = 워크북[시트명]
            else:
                raise ValueError(f"'{시트명}' 시트를 찾을 수 없습니다.")

            추출_결과[항목["이름"]] = 셀_값_읽기(시트, 항목["셀"], 항목["타입"])

        워크북.close()
        return 추출_결과

    finally:
        if 복사본_경로.exists():
            복사본_경로.unlink()  # 작업 후 임시 복사본 삭제


def 결과_워크북_생성(컬럼_목록: list):
    """결과 엑셀 파일의 워크북과 헤더 행을 생성"""
    워크북 = openpyxl.Workbook()
    시트 = 워크북.active
    시트.title = "처리결과"

    헤더_배경 = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    헤더_글꼴 = Font(bold=True, color="FFFFFF")
    중앙_정렬 = Alignment(horizontal="center", vertical="center")

    전체_컬럼 = ["파일명"] + 컬럼_목록 + ["처리상태"]
    for 열번호, 컬럼명 in enumerate(전체_컬럼, start=1):
        셀 = 시트.cell(row=1, column=열번호, value=컬럼명)
        셀.fill = 헤더_배경
        셀.font = 헤더_글꼴
        셀.alignment = 중앙_정렬
        시트.column_dimensions[셀.column_letter].width = max(15, len(컬럼명) * 2.5)

    시트.row_dimensions[1].height = 22
    return 워크북, 시트


def 결과_행_기록(시트, 행번호: int, 파일명: str, 데이터: dict, 컬럼_목록: list, 상태: str):
    """결과 시트에 한 행을 기록"""
    시트.cell(row=행번호, column=1, value=파일명)

    for 열번호, 컬럼명 in enumerate(컬럼_목록, start=2):
        값 = 데이터.get(컬럼명, "") if 데이터 else ""
        시트.cell(row=행번호, column=열번호, value=값)

    마지막_열 = len(컬럼_목록) + 2
    상태_셀 = 시트.cell(row=행번호, column=마지막_열, value=상태)
    상태_셀.font = Font(color="00AA00" if 상태 == "성공" else "FF0000", bold=True)


def 폴더_경로_입력받기() -> Path:
    """실행 시 사용자로부터 폴더 경로를 입력받음"""
    print("=" * 60)
    print("  엑셀 데이터 자동화 처리 프로그램")
    print("=" * 60)

    while True:
        입력값 = input("\n원본 엑셀 파일 폴더 경로를 입력하세요:\n> ").strip().strip('"')
        폴더 = Path(입력값)
        if 폴더.exists() and 폴더.is_dir():
            return 폴더
        print(f"  오류: '{입력값}' 폴더를 찾을 수 없습니다. 다시 입력해주세요.")


def 메인():
    """메인 실행 흐름"""

    # 원본 폴더 경로 결정
    if 원본_폴더:
        입력_폴더 = Path(원본_폴더)
        if not 입력_폴더.exists():
            print(f"오류: 설정된 원본 폴더가 존재하지 않습니다 → {원본_폴더}")
            return
    else:
        입력_폴더 = 폴더_경로_입력받기()

    # 결과/완료 폴더 생성
    결과_경로 = 입력_폴더 / 결과_폴더명
    결과_경로.mkdir(exist_ok=True)

    완료_경로 = None
    if 완료_폴더명:
        완료_경로 = 입력_폴더 / 완료_폴더명
        완료_경로.mkdir(exist_ok=True)

    로그_파일 = 로그_설정(결과_경로)
    로거 = logging.getLogger(__name__)

    # 처리 대상 파일 수집 (임시 파일 제외)
    엑셀_파일_목록 = sorted(
        파일 for 파일 in 입력_폴더.iterdir()
        if 파일.is_file()
        and 파일.suffix.lower() in (".xlsx", ".xls")
        and not 파일.name.startswith("__")
    )

    전체_수 = len(엑셀_파일_목록)
    if 전체_수 == 0:
        로거.warning("처리할 엑셀 파일이 없습니다.")
        return

    로거.info(f"총 {전체_수}개의 엑셀 파일 처리를 시작합니다.")

    # 결과 워크북 초기화
    컬럼_목록 = [항목["이름"] for 항목 in 추출_항목_설정]
    결과_워크북, 결과_시트 = 결과_워크북_생성(컬럼_목록)

    # 통계
    성공_수 = 0
    실패_수 = 0
    실패_파일_목록 = []

    # 파일 순차 처리
    for 순번, 엑셀_파일 in enumerate(엑셀_파일_목록, start=1):
        진행_표시 = f"[{순번}/{전체_수}]"
        로거.info(f"{진행_표시} 처리 중: {엑셀_파일.name}")

        try:
            추출_데이터 = 파일에서_데이터_추출(엑셀_파일, 추출_항목_설정)
            결과_행_기록(결과_시트, 순번 + 1, 엑셀_파일.name, 추출_데이터, 컬럼_목록, "성공")

            # 완료 폴더로 원본 이동
            if 완료_경로:
                shutil.move(str(엑셀_파일), str(완료_경로 / 엑셀_파일.name))

            성공_수 += 1
            로거.info(f"{진행_표시} 완료: {엑셀_파일.name}")

        except Exception as 오류:
            오류_내용 = str(오류)
            로거.error(f"{진행_표시} 실패: {엑셀_파일.name} → {오류_내용}")
            결과_행_기록(결과_시트, 순번 + 1, 엑셀_파일.name, None, 컬럼_목록, f"실패: {오류_내용}")
            실패_수 += 1
            실패_파일_목록.append(엑셀_파일.name)

    # 결과 파일 저장
    결과_파일명 = f"처리결과_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    결과_파일_경로 = 결과_경로 / 결과_파일명
    결과_워크북.save(결과_파일_경로)

    # 최종 요약 출력
    print("\n" + "=" * 60)
    print("  처리 완료 요약")
    print("=" * 60)
    print(f"  전체 파일 수  : {전체_수}개")
    print(f"  성공          : {성공_수}개")
    print(f"  실패          : {실패_수}개")
    print(f"  결과 파일     : {결과_파일_경로}")
    print(f"  로그 파일     : {로그_파일}")

    if 실패_파일_목록:
        print("\n  [실패 파일 목록]")
        for 파일명 in 실패_파일_목록:
            print(f"    - {파일명}")

    print("=" * 60)


if __name__ == "__main__":
    메인()
