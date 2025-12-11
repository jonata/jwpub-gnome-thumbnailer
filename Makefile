DEST:=/usr/bin
THUMB_FOLDER:=/usr/share/thumbnailers
MIME:=/usr/share/mime

VENV:=${CURDIR}/.venv
PY=${VENV}/bin/python

build:
	python3 -m venv ${VENV}
	${PY} -m pip install --upgrade pip
	${PY} -m pip install -r requirements.txt
	${PY} -m pip install PyInstaller
	${PY} -m PyInstaller jwpub-thumbnailer.spec

install-py:
	cp ${CURDIR}/src/jwpub-thumbnailer.py ${DEST}/jwpub-thumbnailer
	chmod a+rx ${DEST}/jwpub-thumbnailer
	$(MAKE) install-mime

install-bin: build
	cp ${CURDIR}/dist/jwpub-thumbnailer ${DEST}/jwpub-thumbnailer
	chmod a+rx ${DEST}/jwpub-thumbnailer
	$(MAKE) install-mime

install-mime:
	cp ${CURDIR}/src/jwpub-thumbnailer.xml ${MIME}/packages/
	update-mime-database ${MIME}
	cp ${CURDIR}/src/jwpub.thumbnailer ${THUMB_FOLDER}/
	echo "Installation completed!"

uninstall:
	rm -f ${DEST}/jwpub-thumbnailer
	rm -f ${THUMB_FOLDER}/jwpub.thumbnailer
	rm -f ${MIME}/packages/jwpub-thumbnailer.xml

clean:
	rm -rf ${VENV} ${CURDIR}/dist ${CURDIR}/build

update: uninstall install-bin
