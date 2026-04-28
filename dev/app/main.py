#this file is the entry point of the project, it assemble each widgets together.
# by going through the other files you might notice that __feature__ is inside the __init__ method
# that is because packages in python don't have the same context, for exemple the 
# pyside6 imports
from PySide6.QtQuick import QQuickWindow, QSGRendererInterface
from PySide6.QtWidgets import QHBoxLayout, QMainWindow, QPushButton, QStackedWidget, QVBoxLayout, QWidget, QApplication

from widgets.pages.loading_page import QLoadingPage

# resource imports
try:
    from resource import compiled_resource_rc # pyright: ignore
except ImportError as err:
     print(
"""
Les images ne sont pas compilées. Veuillez exécuter la commande suivante :

    pyside6-rcc ./dev/app/resource/resource_rc.qrc \
        -o ./dev/app/resource/compiled_resource_rc.py

Assurez-vous également d’être dans le bon répertoire, soit « WMMH_Le_coup_parfait ».
Pour le vérifier, exécutez la commande suivante :

    pwd
"""           )
     exit(1)

# other imports
import sys

# local imports
from widgets.pages.game_page import QGamePage
from widgets.pages.abstract_page import QPage
from widgets.pages.player_name_page import QPlayerNamePage
from widgets.pages.main_page import QMainPage
from widgets.pages.settings_page import QSettingsPage
from widgets.pages.load_page import QLoadGamePage


STYLES = "./dev/app/widgets/styles/main_page_style.qss"

WINDOW_HEIGHT = 600
WINDOW_WIDTH = 1200
from __feature__ import snake_case, true_property # pyright: ignore

WIDGETS = [QMainPage,QPlayerNamePage,QSettingsPage,QLoadGamePage,QGamePage,QLoadingPage]

class QPageHandler(QStackedWidget):
    def __init__(self):
        super().__init__()
        # adding the style sheet
        with open(STYLES) as f:
            self.style_sheet = f.read()

        self.__registered_pages = {}
        self.__render_ui()
    
    def get_page_from_id(self, id:str) -> QPage:
        return self.__registered_pages[id]

    def go_to_page_from_id(self, id:str):
        self.set_current_widget(self.get_page_from_id(id))
        
    def __register_page(self,page: QPage):
        self.__registered_pages[page.page_id] = page


    def __render_ui(self):
        
        #creating the pages
        
        created_pages = [page(self) for page in WIDGETS]
        
        # adding the widgets to the stack
        [self.add_widget(page) for page in created_pages]

        # setting the default widget
        self.set_current_widget(created_pages[0]) # TESTING PAGES
        
        # registering the pages
        [self.__register_page(page) for page in created_pages]

def main():
    app = QApplication(sys.argv)
    window = QMainWindow()

    # setting the window dimensions
    window.minimum_height = WINDOW_HEIGHT
    window.minimum_width = WINDOW_WIDTH

    
    # setting the central widget
    central_widget = QPageHandler()
    window.set_central_widget(central_widget)


    window.show()
    window.window_title = "WMMH: Le coup parfait!"
    sys.exit(app.exec())

main()
