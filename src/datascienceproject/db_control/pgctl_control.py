from dotenv import load_dotenv
import os
import subprocess

load_dotenv()

PG_CTL_PATH = os.getenv('PG_CTL_PATH')
PGDATA_PATH = os.getenv('PGDATA_PATH')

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
		return e

