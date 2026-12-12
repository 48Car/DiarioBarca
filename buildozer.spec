[app]
title = Diario Barca
package.name = diariobarca
package.domain = org.diariobarca
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,db
version = 1.0

requirements = python3,kivy==2.3.0,kivymd==2.0.0,asynckivy,materialyoucolor,plyer,sqlite3,pillow

icon.filename = %(source.dir)s/icona.png
presplash.filename = %(source.dir)s/icona.png

orientation = portrait
fullscreen = 0

android.permissions = POST_NOTIFICATIONS,FOREGROUND_SERVICE,RECEIVE_BOOT_COMPLETED,WAKE_LOCK
android.api = 33
android.minapi = 21
android.archs = arm64-v8a
android.accept_sdk_license = True

services = Scadenze:service.py

[buildozer]
log_level = 2
warn_on_root = 1
