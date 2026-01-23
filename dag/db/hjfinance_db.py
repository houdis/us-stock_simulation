import os
import pymysql
import logging

# 로깅 설정
logging.basicConfig(filename='db_errors.log', level=logging.ERROR)

# 환경 변수에서 BASE_DIR 가져오기, 없으면 기본 경로로 설정
BASE_DIR = os.getenv('PROJECT_BASE', os.path.dirname(os.path.abspath(__file__)))

# DB 설정 (절대 경로 활용)
db_config = {
    "user": "hjfinance",
    "password": "rlagnswn1!",
    "host": "hjfinance.cafe24.com",
    "db": "hjfinance",
    "charset": "utf8"
}

class HjfinanceDb:
    def __init__(self, user, password, host, db, charset='utf8'):
        self.user = user
        self.password = password
        self.host = host
        self.db = db
        self.charset = charset
        self.connection = None
        self.cursor = None

    def connect(self):
        """DB 연결을 설정합니다."""
        self.connection = pymysql.connect(
            user=self.user,
            passwd=self.password,
            host=self.host,
            db=self.db,
            charset=self.charset
        )
        self.cursor = self.connection.cursor()

    def close(self):
        """DB 연결을 닫습니다."""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()

    def execute_query(self, query, args=None):
        """
        쿼리를 실행하고, 변경사항을 커밋합니다.
        :param query: 실행할 SQL 쿼리
        :param args: 쿼리에 전달할 매개변수
        """
        try:
            if args:
                self.cursor.executemany(query, args)
            else:
                self.cursor.execute(query)
            self.connection.commit()
        except Exception as e:
            logging.error(f"Error executing query: {e}", exc_info=True)
            self.connection.rollback()
            raise

    def fetch_query(self, query, args=None):
        """
        SELECT 쿼리를 실행하고 결과를 반환합니다.
        :param query: 실행할 SQL 쿼리
        :param args: 쿼리에 전달할 매개변수
        :return: 쿼리 결과
        """
        try:
            self.cursor.execute(query, args)
            return self.cursor.fetchall()
        except Exception as e:
            logging.error(f"Error fetching query: {e}", exc_info=True)
            raise
