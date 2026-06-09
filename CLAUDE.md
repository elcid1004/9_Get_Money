# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

금융/투자 관련 데이터 수집, 분석, 자동화 작업을 위한 워크스페이스. 네이버 검색, 한국/미국 주식 공시 데이터, YouTube 콘텐츠 분석 등의 MCP 도구를 활용한다.

## Available MCP Tools

### NaverSearch
네이버 검색 및 데이터랩 API.
- `search_news`, `search_blog`, `search_webkr` — 키워드 검색
- `search_shop` — 쇼핑 검색
- `datalab_search` — 검색어 트렌드 (기간: `startDate`/`endDate`, `timeUnit`: day/week/month)
- `datalab_shopping_category`, `datalab_shopping_keywords` — 쇼핑 카테고리/키워드 트렌드
- `datalab_shopping_by_age`, `datalab_shopping_by_gender`, `datalab_shopping_by_device` — 쇼핑 세그먼트 분석
- `get_current_korean_time` — 현재 한국 시간 확인

### UsStockInfo
미국 주식 정보 (Yahoo Finance 기반).
- `get_stock_info` — 종목 기본 정보 (ticker 필수)
- `get_historical_stock_prices` — 과거 주가 (period: 1d/5d/1mo/3mo/6mo/1y/2y/5y/10y/ytd/max)
- `get_financial_statement` — 재무제표 (income_stmt/balance_sheet/cash_flow, quarterly/annual)
- `get_holder_info` — 주주 현황 (institutional/mutual_fund/insider)
- `get_option_expiration_dates`, `get_option_chain` — 옵션 데이터
- `get_recommendations` — 애널리스트 추천
- `get_stock_actions` — 배당/주식분할 이력
- `get_finance_news` — 종목 관련 뉴스

### opendart (DART 전자공시)
금융감독원 전자공시 시스템. `corp_code`가 필요한 API는 먼저 `find_company`로 코드 조회.
- `find_company` — 기업명으로 corp_code 검색
- `get_company_info` — 기업 기본 정보
- `get_financial_account` — 재무제표 계정 (fs_div: OFS 개별/CFS 연결)
- `get_financial_index` — 재무 지표 (ROE, 부채비율 등)
- `get_full_financial_statement` — 전체 재무제표
- `search_disclosures` — 공시 검색 (bgn_de/end_de: YYYYMMDD)
- `get_executives`, `get_employees` — 임원/직원 현황
- `get_largest_shareholders`, `get_major_stock` — 최대주주/주요주주
- `get_dividend_info` — 배당 정보
- `get_capital_change` — 자본 변동
- `get_treasury_stock` — 자사주 현황
- `get_executive_stock` — 임원 주식 소유

### YouTubeData
YouTube 데이터 분석.
- `search_videos` — 영상 검색 (query, maxResults, order: relevance/date/viewCount/rating)
- `get_video_details` — 영상 상세 정보 (통계 포함)
- `get_transcripts` — 자막/스크립트 추출 (languages 지정 가능)
- `get_channel_details`, `get_channel_statistics`, `get_channel_top_videos` — 채널 분석
- `get_trending_videos` — 인기 급상승 영상 (regionCode: KR/US 등)
- `get_video_comments` — 댓글 조회
- `search_live_videos` — 라이브 방송 검색

### KakaoPNB
- `summarize_news` — 뉴스 요약

### 날씨/미세먼지 (20)
- `get_short_term_forcast` — 단기 날씨 예보
- `get_sido_realtime_dust` — 시도별 실시간 미세먼지

## Workflow Notes

- MCP 도구를 사용하기 전에 `get_current_korean_time`으로 현재 날짜를 확인하면 날짜 범위 파라미터 설정에 유용하다.
- DART API는 `find_company` → `corp_code` 획득 → 세부 API 호출 순서로 진행한다.
- 데이터랩 날짜 형식: `YYYY-MM-DD`, DART 날짜 형식: `YYYYMMDD` (형식이 다름에 주의).
