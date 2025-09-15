from time import sleep
from dotenv import load_dotenv
import os
import subprocess
import asyncio

load_dotenv()

PG_CTL_PATH = os.getenv('PG_CTL_PATH')
PGDATA_PATH = os.getenv('PGDATA_PATH')


def db_start() -> int | Exception:
	"""
	Starts a local Postgres database process with the specified PG_CTL and PGDATA.
	By default, creates a logfile inside the PGDATA directory.

	:return: Zero exit code or an Exception
	:rtype: int | Exception
	"""
	try:
		command = [
			PG_CTL_PATH, "-D", PGDATA_PATH,
			"-l", os.path.join(PGDATA_PATH, "log.txt"), "start",
		]

		# redirect stdout and stderr to PIPE to capture and pipe output
		process: subprocess.Popen = subprocess.Popen(
			command,
			stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE,
			text=True,
			creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW,
		)

		# Let it start up
		sleep(3)

		# No exit code = process running
		if process.poll() in [None, 0]:
			return 0

		stdout, stderr = process.communicate()
		return Exception(stderr)

	except Exception as e:
		return e


def db_stop() -> int | Exception:
	"""
	Stops the local Postgres database process.

	:return: Zero exit code or an Exception
	:rtype: int | Exception
	"""
	try:
		command = [
			PG_CTL_PATH, "-D", PGDATA_PATH, "stop",
		]
		subprocess.run(command, check=True)
		return 0  # Stopped successfully
	except subprocess.CalledProcessError as e:
		return e
	except Exception as e:
		return e


def db_status() -> int | Exception:
	"""
	Gets the status of the local Postgres database process using PG_CTL.

	:return: Either an exit code (0 if running, 3 if not running, 4 if PGDATA is invalid) or an Exception
	:rtype: int | Exception
	"""
	try:
		command: list[str] = [
			PG_CTL_PATH, "-D", PGDATA_PATH, "status"
		]

		process = subprocess.run(
			command,
			capture_output=True,
			text=True,
			check=False  # Don't raise errors on non-zero exit codes
		)

		return process.returncode

	except Exception as e:
		return e  # TODO: handle exceptions in a better way

def is_running() -> bool:
	"""Checks if the local Postgres database process is running by running db_status().

	:return: True if running, False otherwise
	:rtype: bool
	"""
	return db_status() == 0


async def async_db_status() -> int | Exception:
	"""An asynchronous wrapper around db_status().

	:return: Either an exit code (0 if running, 3 if not running, 4 if PGDATA is invalid) or an Exception
	:rtype: int | Exception
	"""
	return await asyncio.to_thread(db_status)


async def async_is_running() -> bool:
	"""An asynchronous wrapper around is_running().

	:return: True if running, False otherwise
	:rtype: bool
	"""
	return await asyncio.to_thread(is_running)
