import sys

import numpy as np

from PySide6.QtCore import QDateTime

from shibokensupport import feature # type: ignore[import-not-found]
feature.set_selection(feature.snake_case | feature.true_property)
assert "snake_case" in feature.info() and "true_property" in feature.info()



time = QDateTime.current_date_time()
time_format = "dd-MM-yyyy HH:mm:ss"
time_string = time.to_string(time_format)

time_string_2 = QDateTime.current_date_time().to_string("dd-MM-yyyy HH:mm:ss")

print(time_string)
print(time_string_2)