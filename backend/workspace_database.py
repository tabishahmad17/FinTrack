import os
import certifi
import mysql.connector

from dotenv import load_dotenv

load_dotenv()


def get_workspace_connection():

    return mysql.connector.connect(
        host=os.environ["WORKSPACE_DB_HOST"],
        port=int(os.environ["WORKSPACE_DB_PORT"]),
        user=os.environ["WORKSPACE_DB_USER"],
        password=os.environ["WORKSPACE_DB_PASSWORD"],
        database=os.environ["WORKSPACE_DB_NAME"],

        ssl_ca=certifi.where(),
        ssl_verify_cert=True,
        ssl_verify_identity=True,

        connection_timeout=15,
        autocommit=False,
        use_pure=True,
        pool_name="fintrack_pool",
        pool_size=3,
        pool_reset_session=True,
    )