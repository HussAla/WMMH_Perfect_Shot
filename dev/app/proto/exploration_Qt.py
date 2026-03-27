import sys

import numpy as np

from PySide6.QtCore import QDateTime, QTimer
from PySide6.QtWidgets import QApplication

from shibokensupport import feature # type: ignore[import-not-found]
feature.set_selection(feature.snake_case | feature.true_property)
assert "snake_case" in feature.info() and "true_property" in feature.info()


app = QApplication(sys.argv)

# time = QDateTime.current_date_time()
# time_format = "dd-MM-yyyy HH:mm:ss"
# time_string = time.to_string(time_format)



# print(time_string)
# print(time_string_2)
# print(time_string_3)



def print_time_list():
    time_string_2 = QDateTime.current_date_time().to_string("dd-MM-yyyy HH:mm:ss")
    time_string_3 = QDateTime.current_date_time().add_days(4).to_string("dd-MM-yyyy HH:mm:ss")
    time_string_4 = QDateTime.current_date_time().add_secs(845).to_string("dd-MM-yyyy HH:mm:ss")
    time_string_5 = QDateTime.current_date_time().add_secs(-8450).to_string("dd-MM-yyyy HH:mm:ss")
    time_list = [time_string_2, time_string_3, time_string_4, time_string_5]   
    time_list.sort()
    print(time_list)   

timer = QTimer()
timer.timeout.connect(print_time_list)
timer.start(100)
# timer.single_shot(10, print_time_list)

sys.exit(app.exec())