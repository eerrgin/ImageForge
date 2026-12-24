[app]
title = ImageForge
package.name = imageforge
package.domain = org.eerrgin
source.dir = .
source.include_exts = py,kv,png,jpg,jpeg,webp,txt,json
version = 1.0.0
requirements = python3,kivy,pillow
orientation = portrait
fullscreen = 0
android.permissions = READ_MEDIA_IMAGES,READ_EXTERNAL_STORAGE
android.api = 35
android.build_tools_version = 35.0.0
android.minapi = 23
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
p4a.bootstrap = sdl2

[buildozer]
log_level = 2
warn_on_root = 1
