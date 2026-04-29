# ne pretez pas attention a ce fichier, il ne sert qu'a compuiler les images
# dans un fichier .py
resources: ./dev/app/resource/compiled_resource_rc.py

./dev/app/resource/compiled_resource_rc.py: ./dev/app/resource/resource_rc.qrc
	pyside6-rcc ./dev/app/resource/resource_rc.qrc \
		-o ./dev/app/resource/compiled_resource_rc.py

genpyi:
	python -m PySide6.support.generate_pyi all \
		--feature snake_case true_property \
		--outpath ./typings/PySide6

clean:
	rm -rf ./dev/app/resource/compiled_resource_rc.py

