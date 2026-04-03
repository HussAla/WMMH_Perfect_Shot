from typing import Callable


# -----------------------------------------------------------------------------
import PySide6 
from __feature__ import snake_case, true_property # type: ignore[import-not-found]
# -----------------------------------------------------------------------------

from PySide6.QtCore import Qt, Slot, Signal, QMargins
from PySide6.QtWidgets import QWidget, QLabel, QDoubleSpinBox, QHBoxLayout, QSizePolicy

# -----------------------------------------------------------------------------
from shibokensupport import feature # type: ignore[import-not-found]
feature.set_selection(feature.snake_case | feature.true_property)
assert "snake_case" in feature.info() and "true_property" in feature.info()
# -----------------------------------------------------------------------------


from widgets.utils.q_real_scroll_bar import QRealScrollBar


class QRealScrollSpin(QWidget):
    """A widget that combines a QDoubleSpinBox and a QRealScrollBar for displaying and 
    adjusting a value.
    
    The properties are :
    - title       : str  : The title of the widget.
    - prefix      : str  : The prefix of the value display.
    - suffix      : str  : The suffix of the value display.
    - minimum     : float  : The minimum value of the range.
    - maximum     : float  : The maximum value of the range.
    - single_step : float  : The single step increment/decrement value.
    - page_step   : float  : The page step increment/decrement value.
    - value       : float  : The current value.
    - decimals    : int    : The number of decimal places displayed.

    The slots are :
    - set_range(minimum: float, maximum: float) : Slot to set the range of values.
    - set_value(value: float)                   : Slot to set the current value.
    - setup_tooltip(description: str, details: str = '') : Slot to set up a tooltip for the entire widget.

    The signals are :
    - valueChanged(float)      : Emitted when the value changes.
    - rangeChanged(float, float) : Emitted when the range changes.
    - decimalsChanged(int)     : Emitted when the number of decimals changes.
    """

    valueChanged = Signal(float)
    rangeChanged = Signal(float, float)
    decimalsChanged = Signal(int)

    def __init__(self, title: str = '', parent: QWidget | None = None):
        super().__init__(parent)

        # TODO : validation des intrants

        # Création des variables et widgets
        # self.__display_transform: Callable[[float], float] = lambda x: x
        self._tooltip_description: str = ''
        self._tooltip_details: str = ''
        # self._prefix: str = ''
        # self._suffix: str = ''
        self._title_label: QLabel = QLabel()
        self._value_scroll_bar: QRealScrollBar = QRealScrollBar()
        self._value_spin_box: QDoubleSpinBox = QDoubleSpinBox()

        # Configuration des widgets
        self._title_label.alignment = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter # Qt.AlignLeft | Qt.AlignVCenter : works too but not recognized by mypy
        self._title_label.visible = bool(self._title_label.text)

        range = 0.0, 100.0
        self._value_scroll_bar.orientation = Qt.Orientation.Horizontal # Qt.Horizontal : works too but not recognized by mypy
        self._value_scroll_bar.decimals = 2 # type: ignore[method-assign] # notes: [2] see Notes at the end of the file
        self._value_scroll_bar.set_range(*range)
        self._value_scroll_bar.value = 0.0 # type: ignore[method-assign] # notes: [2] see Notes at the end of the file
        self._value_scroll_bar.minimum_width = 100

        self._value_spin_box.decimals = self._value_scroll_bar.decimals
        self._value_spin_box.set_range(*range)
        self._value_spin_box.value = self._value_scroll_bar.value
        self._value_spin_box.minimum_width = self._value_scroll_bar.minimum_width

        self.title = title
        # self.__update_value_text()

        # Création et configuration du layout
        layout = QHBoxLayout(self)
        layout.add_widget(self._title_label)
        layout.add_widget(self._value_scroll_bar)
        layout.add_widget(self._value_spin_box)
        layout.contents_margins = QMargins(0, 0, 0, 0) # type: ignore[misc] # notes: [3] see Notes at the end of the file

        self._title_label.size_policy = QSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred) # type: ignore[misc] # notes: [3] see Notes at the end of the file
        self._value_scroll_bar.size_policy = QSizePolicy(QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.Preferred) # type: ignore[misc] # notes: [3] see Notes at the end of the file
        self._value_spin_box.size_policy = QSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred) # type: ignore[misc] # notes: [3] see Notes at the end of the file

        # Connexion des signaux
        self._value_scroll_bar.realValueChanged.connect(lambda v: setattr(self._value_spin_box, 'value', v))
        self._value_scroll_bar.realRangeChanged.connect(self._value_spin_box.set_range)
        self._value_scroll_bar.decimalsChanged.connect(lambda v:setattr(self._value_spin_box, 'decimals', v))
        self._value_scroll_bar.realValueChanged.connect(self.valueChanged)     # \
        self._value_scroll_bar.realRangeChanged.connect(self.rangeChanged)     #  >--- Transfert des signaux du QScrollBar interne vers l'extérieur de la classe ScrollValue
        self._value_scroll_bar.decimalsChanged.connect(self.decimalsChanged) # /
        self._value_spin_box.editingFinished.connect(lambda :setattr(self._value_scroll_bar, 'value', self._value_spin_box.value))

    def _update_tooltip(self) -> None:
        text = f'<h3>{self._tooltip_description}</h3>'
        if self._tooltip_details:
            text += f'<p>{self._tooltip_details}</p>'
            text += '<hr>'

        text += f'''<pre>Parameters :
- Decimals : {f'{self.decimals}'}
- Minimum   : {f'{self.minimum:0.{self.decimals}f}'}
- Maximum   : {f'{self.maximum:0.{self.decimals}f}'}
- Prefix    : {f'{self.prefix}'}
- Suffix    : {f'{self.suffix}'}
</pre>'''
        self.tool_tip = text

    @property
    def prefix(self) -> str:
        """Le préfixe du widget."""
        return self._value_spin_box.prefix
    
    @prefix.setter
    def prefix(self, value: str) -> None:
        self._value_spin_box.prefix = value
        self._update_tooltip()

    @property
    def suffix(self) -> str:
        """Le suffixe du widget."""
        return self._value_spin_box.suffix

    @suffix.setter
    def suffix(self, value: str) -> None:
        self._value_spin_box.suffix = value
        self._update_tooltip()

    @property
    def title(self) -> str:
        """Le titre du widget."""
        return self._title_label.text
    
    @title.setter
    def title(self, value: str) -> None:
        self._title_label.text = value
        self._title_label.visible = bool(self._title_label.text)
        self._tooltip_description = value
        self._tooltip_details = ''
        self._update_tooltip()

    @property
    def minimum(self) -> float:
        """La valeur minimale de la plage."""
        return self._value_scroll_bar.minimum
    
    @minimum.setter
    def minimum(self, value: float) -> None:
        self.set_range(value, self._value_scroll_bar.maximum)

    @property
    def maximum(self) -> float:
        """La valeur maximale de la plage."""
        return self._value_scroll_bar.maximum
    
    @maximum.setter
    def maximum(self, value: float) -> None:
        self.set_range(self._value_scroll_bar.minimum, value)

    @property
    def value(self) -> float:
        """La valeur actuelle."""
        return self._value_scroll_bar.value
    
    @value.setter
    def value(self, value: float) -> None:
        self.set_value(value)

    @property
    def decimals(self) -> int:
        """Le nombre de décimales affichées."""
        return self._value_scroll_bar.decimals
    
    @decimals.setter
    def decimals(self, value: int) -> None:
        self._value_scroll_bar.decimals = value # type: ignore[method-assign] # notes: [2] see Notes at the end of the file
        self._update_tooltip()
    
    @property
    def single_step(self) -> float:
        """Le pas de défilement."""
        return self._value_scroll_bar.single_step
    
    @single_step.setter
    def single_step(self, value: float) -> None:
        self._value_scroll_bar.single_step = value # type: ignore[method-assign] # notes: [2] see Notes at the end of the file
        self._value_spin_box.single_step = value

    @property
    def page_step(self) -> float:
        """Le pas de page du défilement."""
        return self._value_scroll_bar.page_step
    
    @page_step.setter
    def page_step(self, value: float) -> None:
        self._value_scroll_bar.page_step = value # type: ignore[method-assign] # notes: [2] see Notes at the end of the file

    @property
    def tooltip(self) -> str:
        """Le texte de l'infobulle."""
        return self.tool_tip

    @Slot(float)
    def set_range(self, minimum: float, maximum: float) -> None:
        """Définit la plage de valeurs."""
        self._value_scroll_bar.set_range(minimum, maximum)
        self._update_tooltip()

    @Slot(float)
    def set_value(self, value: float) -> None:
        """Définit la valeur actuelle."""
        self._value_scroll_bar.value = value # type: ignore[method-assign] # notes: [2] see Notes at the end of the file
        if self.signals_blocked():
            self._value_spin_box.value = value

    def setup_tooltip(self, description: str, details: str = '') -> None:
        self._tooltip_description = description
        self._tooltip_details = details
        self._update_tooltip()






def test_main() -> None:
    import sys
    from PySide6.QtWidgets import QApplication

    app = QApplication(sys.argv)

    v = QRealScrollSpin()
    v.set_range(-100.0, 100.0)
    v.value = 1.0
    v.single_step = 0.01
    v.decimals = 3
    # example of a long tooltip
    v.setup_tooltip("Factor relative to radius", "Adjust the factor relative to the radius of the star. This value is used in various calculations and simulations. Make sure to set it appropriately based on the context of your application.")
    v.show()

    sys.exit(app.exec())

if __name__ == '__main__':
    test_main()





# Notes:
# - [1] The `# type: ignore[no-redef]` comments are used to suppress mypy 
#       warnings about method redefinition when overriding properties. This 
#       is a known limitation in mypy's handling of properties in subclasses.
# 
#       In this case, MyPy generate a false positive, as @Property is not 
#       recognized but should be.
#
# - [2] The `# type: ignore[method-assign]` comments are used to suppress mypy 
#       warnings about assigning to properties that are defined with the
#       @Property decorator. This is necessary because mypy does not
#       recognize the dynamic nature of these properties and assumes
#       they are regular attributes.
#
#       In this case, MyPy generate a false positive, as @Property is not
#       recognized but should be.
#
# - [3] The `# type: ignore[misc]` comments are used to suppress mypy warnings
#       about assigning to properties that are defined with the @Property
#       decorator. This is necessary because mypy does not recognize the
#       dynamic nature of these properties and assumes they are regular
#       attributes.
#
#       In this case, MyPy generate a false positive, as the setter is not
#       recognized but should be.
