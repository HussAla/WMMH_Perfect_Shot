
# Compiles the Qt resources (images, icons) into a Python module.
# Usage: make resources
 
RCC_SRC = dev/app/resource/resource_rc.qrc
RCC_OUT = dev/app/resource/compiled_resource_rc.py
 
.PHONY: resources genpyi clean
 
resources: $(RCC_OUT)
 
$(RCC_OUT): $(RCC_SRC)
	pyside6-rcc $(RCC_SRC) -o $(RCC_OUT)
 
# Generates PySide6 type stubs for the editor (optional)
genpyi:
	python -m PySide6.support.generate_pyi all \
		--feature snake_case true_property \
		--outpath ./typings/PySide6
 
# Cross-platform delete (rm -rf does not work in Windows cmd)
clean:
	python -c "import os; p='$(RCC_OUT)'; os.path.exists(p) and os.remove(p)"
 