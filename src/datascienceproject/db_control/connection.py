from dotenv import load_dotenv
import os

import psycopg2


class ConnectionContextManager:
	"""A context manager for connecting to a database and executing queries.
	"""

	def __init__(self) -> None:
		load_dotenv()

		env_var_names: dict[str, str] = {
			'host':     'DATABASE_HOST',
			'port':     'DATABASE_PORT',
			'user':     'DATABASE_USER',
			'password': 'DATABASE_PASSWORD',
			'dbname':   'DATABASE_NAME',
		}

		local: bool = (os.getenv('USE_LOCAL_DB').lower() == 'true')

		if local:
			for k, v in env_var_names.items():
				env_var_names[k] = 'L' + v

		self._connection: psycopg2.extensions.connection | None = None
		self.__env_var_names: dict[str, str] = env_var_names

	def __enter__(self) -> psycopg2.extensions.connection | None:
		"""Enter the connection context manager.

		:return: a Connection object
		:rtype: psycopg2.connection?
		"""

		try:
			conn: psycopg2.extensions.connection | None = psycopg2.connect(
				host=os.getenv(self.__env_var_names['host']),
				port=os.getenv(self.__env_var_names['port']),
				user=os.getenv(self.__env_var_names['user']),
				password=os.getenv(self.__env_var_names['password']),
				dbname=os.getenv(self.__env_var_names['dbname']),
			)
		except psycopg2.OperationalError:
			conn = None

		self._connection = conn
		return self._connection

	def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
		"""Exit the connection context manager.

		:return: True if the connection was closed successfully
		:rtype: bool
		"""
		if self._connection is not None:
			self._connection.close()
			self._connection = None

		return True

	def commit(self) -> bool:
		"""Commit the current transaction.

		:return: True if the transaction was committed successfully, False otherwise
		:rtype: bool
		"""

		if self._connection is None:
			return False

		self._connection.commit()
		return True

	def rollback(self) -> bool:
		"""Rollback the current transaction.

		:return: True if the transaction was rolled back, False otherwise
		:rtype: bool
		"""

		if self._connection is None:
			return False
		self._connection.rollback()
		return True
