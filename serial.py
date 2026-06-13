import time
import threading

class SerialException(Exception):
	"""Base class for serial port related exceptions."""

class Serial:
	def __init__(self, port, baudrate, timeout=1):
		self._port = port
		self._baudrate = baudrate
		self._timeout = timeout
		self._lock = threading.Lock()
		self._event = threading.Event()
		self._text = b""

	def readline(self):
		deadline = time.time() + (self._timeout or 0)
		while True:
			with self._lock:
				if self._text:
					text = self._text
					self._text = b""
					self._event.clear()
					return text
			remaining = deadline - time.time()
			if remaining <= 0:
				return b""
			self._event.wait(timeout=remaining)

	def _apply(self, data):
		time.sleep(3)
		with self._lock:
			self._text = data
			self._event.set()

	def write(self, data):
		t = threading.Thread(target=self._apply, args=(data,), daemon=True)
		t.start()
		return len(data)

	def close(self):
		with self._lock:
			self._text = b""
			self._event.clear()
