import time
import threading
from typing import Dict, Optional
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class ThrottleController:
	"""Contrôle simple du throttling par domaine."""

	def __init__(self, min_interval_seconds: float = 0.5):
		self.min_interval_seconds = min_interval_seconds
		self._domain_to_last_ts: Dict[str, float] = {}
		self._lock = threading.Lock()

	def wait(self, domain: str) -> None:
		with self._lock:
			last = self._domain_to_last_ts.get(domain, 0.0)
			now = time.time()
			to_wait = self.min_interval_seconds - (now - last)
			if to_wait > 0:
				time.sleep(to_wait)
			self._domain_to_last_ts[domain] = time.time()


def build_retrying_session(
	user_agent: str = "TurfRaceBot/1.0 (+https://example.local)",
	total_retries: int = 3,
	backoff_factor: float = 0.5,
	status_forcelist: Optional[list] = None,
	respect_robots: bool = True,
) -> requests.Session:
	"""Crée une session requests avec retries et UA.

	Args:
		user_agent: UA à utiliser
		total_retries: nombre de retries
		backoff_factor: facteur d'attente exponentielle
		status_forcelist: codes HTTP pour lesquels on retry
		respect_robots: placeholder pour future vérification robots.txt
	"""
	if status_forcelist is None:
		status_forcelist = [429, 500, 502, 503, 504]

	session = requests.Session()
	session.headers.update({"User-Agent": user_agent})

	retry = Retry(
		total=total_retries,
		read=total_retries,
		connect=total_retries,
		backoff_factor=backoff_factor,
		status_forcelist=status_forcelist,
		allowed_methods=frozenset(["GET", "POST"]),
	)
	adapter = HTTPAdapter(max_retries=retry)
	session.mount("http://", adapter)
	session.mount("https://", adapter)
	return session