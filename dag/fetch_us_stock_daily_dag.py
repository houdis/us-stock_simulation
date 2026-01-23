from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import pandas as pd
import yfinance as yf
import time
import sys
import os
import logging
from mysql.connector import Error

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# DB 연결 모듈 임포트
DB_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), 'db'))
sys.path.append(DB_DIR)
from space100_db_stock import Space100Db, db_config  # space100_db_stock.py에서 Space100Db 클래스와 db_config 가져오기

# 수집할 주식 목록
TICKERS = [
    # 3배 레버리지 ETF
    'TQQQ',     # 나스닥 100 3배 Bull
    'SOXL',     # 반도체 3배 Bull
    'UPRO',     # S&P 500 3배 Bull
    'TECL',     # 기술주 3배 Bull
    'FNGU',     # FANG+ 3배 Bull
    'WEBL',     # 인터넷 3배 Bull
    'TNA',      # 러셀 2000 3배 Bull
    'LABU',     # 바이오테크 3배 Bull
    'CURE',     # 헬스케어 3배 Bull
    'DFEN',     # 방산 3배 Bull

    # 3배 인버스 ETF
    'SQQQ',     # 나스닥 100 3배 Bear
    'SOXS',     # 반도체 3배 Bear
    'SPXU',     # S&P 500 3배 Bear
    'TECS',     # 기술주 3배 Bear

    # 2배 레버리지 ETF (섹터)
    'QLD',      # 나스닥 100 2배 Bull
    'SSO',      # S&P 500 2배 Bull
    'UWM',      # 러셀 2000 2배 Bull
    'ROM',      # 기술주 2배 Bull
    'MVV',      # MidCap 400 2배 Bull
    'UYG',      # 금융 2배 Bull
    'URE',      # 부동산 2배 Bull
    'UCC',      # 소비재 서비스 2배 Bull
    'SAA',      # SmallCap 600 2배 Bull
    'UXI',      # 산업재 2배 Bull
    'UYM',      # 원자재 2배 Bull
    'UGE',      # 소비재 2배 Bull

    # 개별 종목 2배 레버리지 ETF
    'TSLL',     # 테슬라 2배 Bull
    'NVDL',     # 엔비디아 2배 Bull
    'MSTX',     # 마이크로소프트 2배 Bull
    'AMZU',     # 아마존 2배 Bull
    'AAPU',     # 애플 2배 Bull
    'CONL',     # 코인베이스 2배 Bull
    'GOOU',     # 구글 2배 Bull
    'METL',     # 메타 2배 Bull

    # 개별 종목 2배 인버스 ETF
    'TSLQ',     # 테슬라 2배 Bear
    'NVDS',     # 엔비디아 2배 Bear
    'MSTZ',     # 마이크로소프트 2배 Bear

    # 주요 ETF
    'SPY',      # S&P 500
    'QQQ',      # 나스닥 100
    'IWM',      # 러셀 2000
    'DIA',      # 다우존스
    'VTI',      # 전체 미국 주식시장
    'VOO',      # S&P 500 (Vanguard)

    # 주요 개별 주식
    'AAPL',     # 애플
    'MSFT',     # 마이크로소프트
    'NVDA',     # 엔비디아
    'GOOGL',    # 구글
    'AMZN',     # 아마존
    'META',     # 메타
    'TSLA',     # 테슬라
    'AMD',      # AMD
    'NFLX',     # 넷플릭스
    'AVGO',     # 브로드컴
    'COIN',     # 코인베이스
    'PLTR',     # 팔란티어
    'SHOP',     # 쇼피파이
    'SQ',       # 블록(구 스퀘어)
    'ARKK',     # ARK 이노베이션 ETF
    'BABA',     # 알리바바
    'BA',       # 보잉
    'DIS',      # 디즈니
    'JPM',      # JP모건
    'V',        # 비자
]

def create_tables_if_not_exists(db):
    """필요한 테이블 생성"""

    # 일봉 데이터 테이블
    create_daily_table = """
    CREATE TABLE IF NOT EXISTS us_stock_daily (
        id BIGINT AUTO_INCREMENT PRIMARY KEY,
        ticker VARCHAR(20) NOT NULL,
        trade_date DATE NOT NULL,
        open_price DECIMAL(20, 4),
        high_price DECIMAL(20, 4),
        low_price DECIMAL(20, 4),
        close_price DECIMAL(20, 4),
        adj_close_price DECIMAL(20, 4),
        volume BIGINT,
        group_no VARCHAR(20),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE KEY uk_ticker_date (ticker, trade_date),
        INDEX idx_ticker (ticker),
        INDEX idx_trade_date (trade_date),
        INDEX idx_group_no (group_no)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    COMMENT='미국 주식 일봉 데이터';
    """

    # 수집 로그 테이블
    create_log_table = """
    CREATE TABLE IF NOT EXISTS us_stock_collection_logs (
        id BIGINT AUTO_INCREMENT PRIMARY KEY,
        ticker VARCHAR(20) NOT NULL,
        collection_status VARCHAR(20) NOT NULL,
        error_message TEXT,
        records_collected INT DEFAULT 0,
        execution_time_seconds DECIMAL(10, 2),
        group_no VARCHAR(20),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        INDEX idx_ticker (ticker),
        INDEX idx_status (collection_status),
        INDEX idx_group_no (group_no),
        INDEX idx_created_at (created_at)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    COMMENT='미국 주식 데이터 수집 로그';
    """

    try:
        logger.info("테이블 생성 시작...")
        db.cursor.execute(create_daily_table)
        db.connection.commit()
        logger.info("us_stock_daily 테이블 생성/확인 완료")

        db.cursor.execute(create_log_table)
        db.connection.commit()
        logger.info("us_stock_collection_logs 테이블 생성/확인 완료")

    except Exception as e:
        logger.error(f"테이블 생성 실패: {e}")
        raise

def execute_single_query(db, query, params):
    """단일 쿼리 실행 함수"""
    try:
        db.cursor.execute(query, params)
        db.connection.commit()
        return True
    except Exception as e:
        logger.error(f"쿼리 실행 실패: {e}")
        return False

def fetch_stock_data(ticker, period='5d'):
    """yfinance를 사용하여 주식 데이터 조회"""
    try:
        logger.info(f"데이터 다운로드 시작: {ticker}")

        # yfinance로 데이터 다운로드
        stock = yf.Ticker(ticker)
        df = stock.history(period=period)

        if df.empty:
            logger.warning(f"데이터 없음: {ticker}")
            return None

        # 인덱스를 trade_date 컬럼으로 변환
        df.reset_index(inplace=True)
        df.rename(columns={'Date': 'trade_date'}, inplace=True)

        # 날짜만 추출 (시간 제거)
        df['trade_date'] = pd.to_datetime(df['trade_date']).dt.date

        # 컬럼명 변경
        df.rename(columns={
            'Open': 'open_price',
            'High': 'high_price',
            'Low': 'low_price',
            'Close': 'close_price',
            'Volume': 'volume'
        }, inplace=True)

        # adj_close_price 추가 (yfinance는 자동으로 조정된 종가 제공)
        df['adj_close_price'] = df['close_price']

        # ticker 컬럼 추가
        df['ticker'] = ticker

        logger.info(f"데이터 다운로드 완료: {ticker} ({len(df)}개 레코드)")
        return df[['ticker', 'trade_date', 'open_price', 'high_price', 'low_price',
                   'close_price', 'adj_close_price', 'volume']]

    except Exception as e:
        logger.error(f"데이터 다운로드 실패 {ticker}: {e}")
        return None

def fetch_and_store_stock_daily_data():
    """주식 일봉 데이터 수집 및 DB 저장"""

    # 일봉 데이터 저장 쿼리 (UPSERT)
    upsert_query = """
        INSERT INTO us_stock_daily (
            ticker, trade_date, open_price, high_price, low_price,
            close_price, adj_close_price, volume, group_no
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            open_price = VALUES(open_price),
            high_price = VALUES(high_price),
            low_price = VALUES(low_price),
            close_price = VALUES(close_price),
            adj_close_price = VALUES(adj_close_price),
            volume = VALUES(volume),
            group_no = VALUES(group_no)
    """

    # 로그 저장 쿼리
    log_query = """
        INSERT INTO us_stock_collection_logs (
            ticker, collection_status, error_message, records_collected,
            execution_time_seconds, group_no
        )
        VALUES (%s, %s, %s, %s, %s, %s)
    """

    try:
        # group_no 생성 (년월일시분초)
        group_no = datetime.now().strftime('%Y%m%d%H%M%S')

        # DB 연결
        with Space100Db(**db_config) as db:
            # 테이블 생성
            create_tables_if_not_exists(db)

            error_list = []
            success_count = 0
            total_records = 0

            for ticker in TICKERS:
                start_time = time.time()
                try:
                    logger.info(f"데이터 수집 시작: {ticker}")

                    # 주식 데이터 조회 (최근 5일)
                    df = fetch_stock_data(ticker, period='5d')

                    if df is None or df.empty:
                        # 실패 로그 저장
                        execute_single_query(db, log_query, [
                            ticker, 'FAILED', '데이터 조회 실패', 0,
                            time.time() - start_time, group_no
                        ])
                        error_list.append(ticker)
                        continue

                    # 데이터 저장
                    records_saved = 0
                    for _, row in df.iterrows():
                        success = execute_single_query(db, upsert_query, [
                            row['ticker'],
                            row['trade_date'],
                            float(row['open_price']) if pd.notna(row['open_price']) else None,
                            float(row['high_price']) if pd.notna(row['high_price']) else None,
                            float(row['low_price']) if pd.notna(row['low_price']) else None,
                            float(row['close_price']) if pd.notna(row['close_price']) else None,
                            float(row['adj_close_price']) if pd.notna(row['adj_close_price']) else None,
                            int(row['volume']) if pd.notna(row['volume']) else None,
                            group_no
                        ])
                        if success:
                            records_saved += 1

                    # 성공 로그 저장
                    execution_time = time.time() - start_time
                    execute_single_query(db, log_query, [
                        ticker, 'SUCCESS', None, records_saved, execution_time, group_no
                    ])

                    success_count += 1
                    total_records += records_saved
                    logger.info(f"데이터 저장 완료: {ticker} ({records_saved}개 레코드, {execution_time:.2f}초)")

                except Exception as e:
                    error_msg = f"처리 실패 {ticker}: {str(e)}"
                    logger.error(error_msg)

                    # 실패 로그 저장
                    execution_time = time.time() - start_time
                    execute_single_query(db, log_query, [
                        ticker, 'FAILED', error_msg, 0, execution_time, group_no
                    ])
                    error_list.append(ticker)

                # API 호출 간격 조절
                time.sleep(0.5)

            logger.info(f"수집 완료: 성공 {success_count}개, 실패 {len(error_list)}개, 총 {total_records}개 레코드")
            if error_list:
                logger.error(f"실패한 티커: {error_list}")

    except Exception as e:
        logger.error(f"전체 처리 실패: {e}")
        raise

# Airflow DAG 정의
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
    'start_date': datetime(2024, 1, 1),
}

dag = DAG(
    'fetch_us_stock_daily_dag',
    default_args=default_args,
    description='Fetch and store US stock daily data using yfinance',
    schedule_interval='0 * * * *',  # 매시간 실행
    catchup=False,
    tags=['stock', 'daily', 'yfinance'],
)

fetch_task = PythonOperator(
    task_id='fetch_us_stock_daily_data',
    python_callable=fetch_and_store_stock_daily_data,
    dag=dag,
)
