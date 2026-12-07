
# -*- coding: utf-8 -*-
"""기록 CSV를 읽어 분류별로 묶어 보는 프로그램."""

import csv
import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값.replace(",", ""))
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 묶기(남김):
    """분류별 합계, 건수, 최댓값을 한 번의 반복으로 계산한다."""
    합계 = {}
    건수 = {}
    최대 = {}

    for 날짜, 분류, 값 in 남김:
        합계[분류] = 합계.get(분류, 0) + 값
        건수[분류] = 건수.get(분류, 0) + 1

        if 분류 not in 최대 or 값 > 최대[분류]:
            최대[분류] = 값

    return 합계, 건수, 최대


def 표_찍기(제목, 표, 단위=""):
    """분류별 집계 결과를 큰 값부터 출력한다."""
    print()
    print("[%s]" % 제목)

    for 분류 in sorted(표, key=lambda k: -표[k]):
        print("  %-12s %10s %s" % (
            분류, format(표[분류], ","), 단위
        ))


def 결과_저장하기(합계, 건수, 최대, 설정,
                 경로="data/가계부_분석결과.csv"):
    """분석 결과를 CSV 파일로 저장한다."""
    with open(경로, "w", encoding="utf-8-sig", newline="") as f:
        쓰기 = csv.writer(f)
        쓰기.writerow(["항목", "합계", "건수", "최댓값", "단위"])

        for 분류 in sorted(합계, key=lambda k: -합계[k]):
            쓰기.writerow([
                분류,
                합계[분류],
                건수[분류],
                최대[분류],
                설정["단위"]
            ])

    print()
    print("분석 결과 저장 완료: " + 경로)
    return 경로


def 분석하고_출력하기(남김, 설정):
    """분류별 집계 결과와 전체 평균을 출력한다."""
    단위 = 설정["단위"]

    합계, 건수, 최대 = 묶기(남김)

    표_찍기("분류별 합계", 합계, 단위)
    표_찍기("분류별 건수", 건수, "건")
    표_찍기("분류별 최댓값", 최대, 단위)

    결과_저장하기(합계, 건수, 최대, 설정)

    print()
    if len(남김) > 0:
        전체합 = sum(값 for 날짜, 분류, 값 in 남김)
        print("전체 평균: %.1f %s" % (
            전체합 / len(남김), 단위
        ))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def main():
    설정 = config.설정()

    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)

    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())
    ))

    분석하고_출력하기(남김, 설정)


if __name__ == "__main__":
    main()
