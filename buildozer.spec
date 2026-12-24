[app]
title = ImageForge
package.name = imageforge
package.domain = org.eerrgin
source.dir = .
source.include_exts = py,png,jpg,jpeg,webp,bmp,tif,tiff,txt,json
source.include_patterns = app/*
version = 1.1.0
# Kivy 2.2.1: no libthorvg (fixes IndexError on clang_lib_dir glob)
requirements = python3,kivy==2.2.1,pillow,pyjnius,android
orientation = portrait
fullscreen = 0
android.permissions = READ_MEDIA_IMAGES,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE
android.api = 33
android.minapi = 24
android.ndk = 25b
android.archs = arm64-v8a
android.accept_sdk_license = True
android.release_artifact = apk
p4a.bootstrap = sdl2
p4a.branch = develop

[buildozer]
log_level = 2
warn_on_root = 0
