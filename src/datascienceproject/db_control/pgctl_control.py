from time import sleep
from dotenv import load_dotenv
import os
import sys
import subprocess

load_dotenv()

PG_CTL_PATH = os.getenv('PG_CTL_PATH')
PGDATA_PATH = os.getenv('PGDATA_PATH')


def db_start() -> int | Exception:
	try:
		command = [
			"cmd.exe",
			PG_CTL_PATH, "-D", PGDATA_PATH,
			"-l", os.path.join(PGDATA_PATH, "log.txt"), "start",
		]

		# redirect stdout and stderr to PIPE to capture and pipe output
		process: subprocess.Popen = subprocess.Popen(
			command,
			stdout=sys.stdout, stderr=sys.stderr, stdin=sys.stdin,
			text=True,
			creationflags=subprocess.CREATE_NEW_CONSOLE,
		)

		# Let it start up
		sleep(3)

		# No exit code = process running
		if process.poll() is None:
			return 0
		else:
			stdout, stderr = process.communicate()
			return Exception(stderr)
	except Exception as e:
		return e


def db_stop() -> int | Exception:
	try:
		command = [
			PG_CTL_PATH, "-D", PGDATA_PATH, "stop",
		]
		subprocess.run(command, check=True)
		return 0
	except subprocess.CalledProcessError as e:
		return e
	except Exception as e:
		return e


def db_status() -> int | Exception:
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
	return db_status() == 0

