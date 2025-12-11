# jwpub-gnome-thumbnailer

GNOME desktop thumbnailer for JW Library Publications (*.jwpub) and JW Library Playlists (*.jwlplaylist)

![Screenshot](screenshot.png)

# Installation
1. Quit all Nautilus processes: `nautilus -q`
   - __Even if you currently do not have any Nautilus windows open, you should run the command above!__

2. Delete thumbnails folder: `rm -r ~/.cache/thumbnails`

3. Clone the repository: `git clone git@github.com:jonata/jwpub-gnome-thumbnailer.git`

4. Change directory: `cd jwpub-gnome-thumbnailer`

5. Build and install:
   - You can choose between two installation methods:
     - Install with PyInstaller binary (recommended):
       If you want to install the PyInstaller binary version, which is more self-contained:
       - Run make: `make`
       - Run make install-bin: `sudo make install-bin`
     - Install the raw .py version:
       If you prefer to install the raw Python script version (requires Python 3 and dependencies installed system wide):
       - Run make install: `sudo make install-py`
    
From now on, the thumbnails should be visible.

# Uninstallation

To uninstall the thumbnailer, run:
- Run make uninstall: `sudo make uninstall`